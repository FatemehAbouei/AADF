"""Local workflow coordinator. OpenCode is the model runtime; this is the state gate."""
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from aadf import root_path, database, read_state

ROLES = ("tester", "reviewer", "security", "documentation")
ACTIVE = ("implementation", "verification", "review", "finalize")
TERMINAL = ("done", "cancelled")
LIMIT_TEXT = 12000

def now():
    return datetime.now(timezone.utc).isoformat()

def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)

def required(text, label):
    if not isinstance(text, str) or not text.strip() or len(text) > LIMIT_TEXT:
        raise ValueError(f"{label} must be nonempty and <= {LIMIT_TEXT} characters")
    return text.strip()

def state_path(root):
    # Reuse v0.2 root safety, but keep the databases separate.
    path = database(root).with_name("orchestrator.sqlite3")
    if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Unsafe orchestration state path")
    return path

def plan_file(path, root):
    path = path.resolve()
    if not path.is_relative_to(root) or not path.is_file() or path.stat().st_size > 100000:
        raise ValueError("Plan must be a local JSON file under the project, <= 100 KB")
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(raw, dict):
        raise ValueError("Plan must be a JSON object")
    if set(raw) - {"scope", "acceptance", "task_ids", "verification"}:
        raise ValueError("Unknown plan fields")
    scope = required(raw.get("scope"), "scope")
    acceptance = raw.get("acceptance")
    if not isinstance(acceptance, list) or not acceptance or len(acceptance) > 30:
        raise ValueError("acceptance must be a nonempty list (max 30)")
    acceptance = [required(x, "acceptance criterion") for x in acceptance]
    ids = raw.get("task_ids")
    if not isinstance(ids, list) or not ids or len(ids) > 100 or any(type(i) is not int or i < 1 for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("task_ids must be distinct positive IDs from the existing tracker")
    tasks = {x["id"]: x for x in read_state(database(root))}
    if set(ids) - tasks.keys():
        raise ValueError("Unknown task ID(s); register approved tasks first")
    verification = raw.get("verification")
    if not isinstance(verification, list) or not verification or len(verification) > 10:
        raise ValueError("verification must contain 1-10 test argv lists")
    for args in verification:
        if not isinstance(args, list) or not args or len(args) > 50 or any(not isinstance(x, str) or not x or len(x) > 1000 or "\x00" in x for x in args):
            raise ValueError("Each test must be a nonempty argv list, not a shell command")
        # No shell launchers. Python alias is this interpreter; other binaries
        # are resolved once when approving and stored in the signed-off plan.
        if args[0].lower() in {"cmd","cmd.exe","powershell","powershell.exe","pwsh","pwsh.exe","bash","sh","zsh","fish","wsl","wsl.exe","opencode","opencode.exe"}:
            raise ValueError("Shell/agent launchers are not allowed as verification commands")
    return {"scope":scope, "acceptance":acceptance, "task_ids":ids, "verification":verification}

def executable(argv, root):
    name = argv[0]
    if name.lower() in ("python", "python3"):
        path = sys.executable
    elif Path(name).is_absolute():
        path = name
    elif "/" in name or "\\" in name:
        path = str(root / name)
    else:
        path = shutil.which(name)
    if not path or not Path(path).is_file():
        raise ValueError(f"Test executable not found: {name}")
    path = Path(path).resolve()
    if path.suffix.lower() in (".cmd",".bat",".ps1",".sh") or path.stem.lower() in {"cmd","powershell","pwsh","bash","sh","zsh","fish","wsl","opencode"}:
        raise ValueError("Use direct executable or Python module, not a shell wrapper")
    return [str(path), *argv[1:]]

@contextmanager
def write_db(path):
    path.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(path, timeout=15)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS runs(
        id INTEGER PRIMARY KEY, goal TEXT NOT NULL, plan TEXT NOT NULL,
        plan_hash TEXT NOT NULL, mode TEXT NOT NULL, phase TEXT NOT NULL,
        retries INTEGER NOT NULL, max_retries INTEGER NOT NULL,
        steps INTEGER NOT NULL, max_steps INTEGER NOT NULL,
        created REAL NOT NULL, max_seconds INTEGER NOT NULL,
        allowed INTEGER NOT NULL DEFAULT 0, reason TEXT NOT NULL DEFAULT '',
        return_phase TEXT NOT NULL DEFAULT '', approved INTEGER NOT NULL DEFAULT 0)""")
        db.execute("""CREATE TABLE IF NOT EXISTS audit(
        id INTEGER PRIMARY KEY, run_id INTEGER NOT NULL, kind TEXT NOT NULL,
        data TEXT NOT NULL, created TEXT NOT NULL)""")
        yield db

@contextmanager
def read_db(path):
    if not path.is_file():
        yield None; return
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        yield db

def event(db, run_id, kind, data):
    db.execute("INSERT INTO audit(run_id,kind,data,created) VALUES(?,?,?,?)",(run_id,kind,dump(data),now()))

def get(db, run_id):
    r = db.execute("SELECT * FROM runs WHERE id=?", (run_id,)).fetchone() if db else None
    if r is None: raise ValueError("Unknown run ID")
    return dict(r)

def update(db, rid, **fields):
    # All field names are constants in our own calls.
    db.execute("UPDATE runs SET "+",".join(f"{k}=?" for k in fields)+" WHERE id=?", (*fields.values(),rid))

def view(row):
    r=dict(row);r["plan"]=json.loads(r["plan"])
    r["remaining_seconds"]=max(0,round(r["created"]+r["max_seconds"]-time.time()))
    return r

def enter(db,r,expected):
    if r["phase"] != expected: raise ValueError(f"Expected {expected}; current phase {r['phase']}")
    if not r["approved"]: raise ValueError("Approve this plan first")
    if r["steps"] >= r["max_steps"] or time.time()-r["created"]>=r["max_seconds"]:
        update(db,r["id"],phase="blocked",reason="Run budget exhausted",return_phase=expected,allowed=0)
        event(db,r["id"],"budget_exhausted",{"phase":expected})
        return False
    if r["mode"]=="manual" and not r["allowed"]: raise ValueError("Manual mode: explicit phase approval required (allow)")
    update(db,r["id"],steps=r["steps"]+1,allowed=0)
    return True

def fail_attempt(db,r,reason,origin):
    blocked=r["retries"]>=r["max_retries"]
    retry=r["retries"] if blocked else r["retries"]+1
    update(db,r["id"],retries=retry,phase="blocked" if blocked else "implementation",reason=("Retry budget exhausted: "+reason) if blocked else reason,return_phase="",allowed=0)
    event(db,r["id"],"retry_exhausted" if blocked else "retry",{"origin":origin,"reason":reason,"retry":retry,"limit":r["max_retries"]})

def test_environment():
    # Keep normal PATH/system settings, remove common model keys.
    return {k:v for k,v in os.environ.items() if not any(w in k.lower() for w in ("api_key","apikey","token","secret","password","credential","authorization"))}

def run_tests(root, plan, seconds, run_id):
    results=[]
    deadline=time.monotonic()+seconds
    for argv in plan["verification"]:
        remaining=deadline-time.monotonic()
        if remaining<=0:
            results.append({"argv":argv,"exit_code":None,"error":"Time budget exhausted"});break
        start=time.monotonic()
        # Output stays local; cap retained tail. No shell is used.
        with tempfile.TemporaryFile() as out:
            try:
                result=subprocess.run(argv,cwd=root,env=test_environment(),stdout=out,stderr=subprocess.STDOUT,timeout=max(0.1,min(remaining,300)),shell=False)
                code=result.returncode;error=""
            except (OSError,subprocess.TimeoutExpired) as exc:
                code=None;error=str(exc)
            out.seek(0,os.SEEK_END);size=out.tell();out.seek(max(0,size-12000))
            tail=out.read(12000).decode("utf-8",errors="replace")
        if "unittest" in argv and "Ran 0 tests" in tail:
            error="unittest discovered zero tests"
        results.append({"argv":argv,"exit_code":code,"error":error,"seconds":round(time.monotonic()-start,3),"output_bytes":size,"tail":tail})
        if code!=0 or error: break
    return results

def parse():
    p=argparse.ArgumentParser(description="AADF v0.3 bounded workflow state machine")
    p.add_argument("--root",type=Path,default=root_path())
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("start");a.add_argument("goal");a.add_argument("--plan",type=Path,required=True)
    a.add_argument("--mode",choices=("manual","bounded"),default="bounded")
    a.add_argument("--max-retries",type=int,default=3);a.add_argument("--max-steps",type=int,default=30);a.add_argument("--max-minutes",type=int,default=90)
    for cmd in ("approve","allow","implemented","verify","review","complete","block","resume","cancel","recover","rework","status","history","next"):
        a=sub.add_parser(cmd);a.add_argument("id",type=int)
        if cmd=="approve": a.add_argument("--hash",required=True)
        if cmd in ("allow","implemented","block","resume","cancel","recover","rework","complete"):a.add_argument("--note",required=True)
        if cmd=="review":a.add_argument("--file",type=Path,required=True)
    sub.add_parser("list")
    return p,p.parse_args()

def review_file(path,root):
    path=path.resolve()
    if not path.is_relative_to(root) or not path.is_file() or path.stat().st_size>100000: raise ValueError("Review file must be local JSON <=100 KB")
    data=json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data,list) or len(data)!=len(ROLES) or any(not isinstance(x,dict) for x in data): raise ValueError("Four review objects required")
    if set(x.get("role") for x in data)!=set(ROLES): raise ValueError("Required roles: "+", ".join(ROLES))
    ids=[]
    for r in data:
        if r.get("verdict") not in ("pass","fail","unavailable"):raise ValueError("Invalid review verdict")
        required(r.get("evidence"),"review evidence")
        if r["verdict"]!="unavailable":ids.append(required(r.get("invocation"),"actual invocation reference"))
    if len(set(ids))!=len(ids):raise ValueError("Review invocation references must be distinct")
    return data

def main():
    p,a=parse();root=a.root.resolve()
    try:
        path=state_path(root)
        if a.cmd in ("status","list","history","next"):
            with read_db(path) as db:
                if a.cmd=="list":
                    result=[view(x) for x in db.execute("SELECT * FROM runs ORDER BY id")] if db else []
                elif a.cmd=="history":
                    get(db,a.id)
                    result=[{**dict(x),"data":json.loads(x["data"])} for x in db.execute("SELECT * FROM audit WHERE run_id=? ORDER BY id",(a.id,))]
                else:
                    result=view(get(db,a.id))
                    if a.cmd=="next":
                        result["within_budget"]=result["steps"]<result["max_steps"] and result["remaining_seconds"]>0 and result["retries"]<=result["max_retries"]
                        result["next_action"]={"awaiting_approval":"Ask user to approve displayed plan/hash","implementation":"Delegate approved work from primary Build session","verification":"Run verify for approved test argv","verifying":"Verification in progress; do not start a duplicate","review":"Invoke independent tester/reviewer/security/documentation; submit actual reports","finalize":"Check acceptance, update linked tracker tasks with evidence, then complete","blocked":"Stop and report; resume only as allowed after explicit approval","done":"No more work","cancelled":"No more work"}[result["phase"]]
                print(json.dumps(result,ensure_ascii=False,indent=2))
            return
        if a.cmd=="start":
            if not (0<=a.max_retries<=10 and 1<=a.max_steps<=100 and 1<=a.max_minutes<=240):raise ValueError("Budget outside supported range")
            raw=plan_file(a.plan,root)
            raw["verification"]=[executable(v,root) for v in raw["verification"]]
            text=dump(raw);digest=hashlib.sha256(text.encode()).hexdigest()
            with write_db(path) as db:
                if db.execute("SELECT 1 FROM runs WHERE phase NOT IN ('done','cancelled')").fetchone():raise ValueError("An unfinished run exists; resume or explicitly cancel it instead of duplicating")
                cur=db.execute("INSERT INTO runs(goal,plan,plan_hash,mode,phase,retries,max_retries,steps,max_steps,created,max_seconds) VALUES(?,?,?,?,?,?,?,?,?,?,?)",(required(a.goal,"goal"),text,digest,a.mode,"awaiting_approval",0,a.max_retries,0,a.max_steps,time.time(),a.max_minutes*60))
                rid=cur.lastrowid;event(db,rid,"start",{"plan_hash":digest})
                print(json.dumps(view(get(db,rid)),ensure_ascii=False,indent=2))
            return
        if a.cmd=="verify":
            with write_db(path) as db:
                r=get(db,a.id)
                if not enter(db,r,"verification"):
                    print(json.dumps(view(get(db,a.id)),ensure_ascii=False,indent=2)); return
                update(db,a.id,phase="verifying")
                event(db,a.id,"verify_started",{})
            results=run_tests(root,json.loads(r["plan"]),max(0,r["created"]+r["max_seconds"]-time.time()),a.id)
            with write_db(path) as db:
                current=get(db,a.id)
                if current["phase"]!="verifying":raise ValueError("Run changed during verification; inspect results manually")
                event(db,a.id,"verification",results)
                if results and all(x["exit_code"]==0 and not x["error"] for x in results) and len(results)==len(json.loads(r["plan"])["verification"]):
                    update(db,a.id,phase="review",reason="",allowed=0)
                elif any(x["exit_code"] is None for x in results):
                    update(db,a.id,phase="blocked",return_phase="verification",reason="Test could not run or timed out; inspect process before resuming",allowed=0)
                else:fail_attempt(db,current,"Actual test command failed; inspect verification event","verification")
                print(json.dumps({"run":view(get(db,a.id)),"results":results},ensure_ascii=False,indent=2))
            return
        with write_db(path) as db:
            r=get(db,a.id);phase=r["phase"]
            if a.cmd=="approve":
                if phase!="awaiting_approval" or a.hash!=r["plan_hash"]:raise ValueError("Wrong phase or plan hash")
                update(db,a.id,approved=1,phase="implementation",allowed=0);event(db,a.id,"approved",{"plan_hash":a.hash})
            elif a.cmd=="allow":
                if r["mode"]!="manual" or phase not in ACTIVE:raise ValueError("allow is for active manual-mode phases")
                update(db,a.id,allowed=1);event(db,a.id,"phase_approval",{"phase":phase,"note":required(a.note,"approval note")})
            elif a.cmd=="implemented":
                if enter(db,r,"implementation"):
                    event(db,a.id,"implementation",{"note":required(a.note,"implementation evidence")});update(db,a.id,phase="verification",reason="")
            elif a.cmd=="review":
                reviews=review_file(a.file,root)
                if enter(db,r,"review"):
                    event(db,a.id,"reviews",reviews)
                    if any(x["verdict"]=="unavailable" for x in reviews):
                        update(db,a.id,phase="blocked",return_phase="review",reason="Independent reviewer unavailable",allowed=0)
                    elif any(x["verdict"]=="fail" for x in reviews):
                        fail_attempt(db,r,"Independent review found a failure; inspect reviews event","review")
                    else:update(db,a.id,phase="finalize",reason="",allowed=0)
            elif a.cmd=="complete":
                tasks={t["id"]:t for t in read_state(database(root))}
                if any(tasks.get(i,{}).get("state")!="done" for i in json.loads(r["plan"])["task_ids"]):raise ValueError("Linked tasks must be verified and marked done first")
                if enter(db,r,"finalize"):
                    update(db,a.id,phase="done",reason="");event(db,a.id,"complete",{"note":required(a.note,"final evidence")})
            elif a.cmd=="block":
                if phase not in ACTIVE:raise ValueError("Only active phases can be blocked")
                update(db,a.id,phase="blocked",return_phase=phase,reason=required(a.note,"block reason"),allowed=0);event(db,a.id,"blocked",{"phase":phase,"note":a.note})
            elif a.cmd=="resume":
                if phase!="blocked":raise ValueError("Only blocked runs can resume")
                if not r["approved"] or r["return_phase"] not in ACTIVE or r["retries"]>r["max_retries"] or r["steps"]>=r["max_steps"] or time.time()-r["created"]>=r["max_seconds"]:
                    raise ValueError("Exhausted or invalid run; explicitly cancel and create a newly approved run")
                update(db,a.id,phase=r["return_phase"],return_phase="",reason="",allowed=0);event(db,a.id,"resumed",{"note":required(a.note,"resume evidence")})
            elif a.cmd=="recover":
                if phase!="verifying":raise ValueError("recover only applies to an interrupted verification")
                note=required(a.note,"confirmation previous test process and children have stopped")
                update(db,a.id,phase="blocked",return_phase="verification",reason=note,allowed=0);event(db,a.id,"recovered",{"note":note})
            elif a.cmd=="rework":
                if phase not in ("verification","review","finalize"):raise ValueError("rework requires an active post-implementation phase")
                fail_attempt(db,r,required(a.note,"reason for invalidating evidence"),phase)
            elif a.cmd=="cancel":
                if phase in TERMINAL:raise ValueError("Run already terminal")
                if phase=="verifying":raise ValueError("Verification may still be running; wait for it or use recover after checking the process")
                update(db,a.id,phase="cancelled",reason=required(a.note,"cancel note"),allowed=0);event(db,a.id,"cancelled",{"note":a.note})
            print(json.dumps(view(get(db,a.id)),ensure_ascii=False,indent=2))
    except (ValueError,TypeError,KeyError,OSError,sqlite3.Error) as exc:
        p.exit(1,f"ERROR: {exc}\n")

if __name__=="__main__":main()
