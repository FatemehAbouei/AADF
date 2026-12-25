"""Non-destructive install; exact v0.1/v0.2 files can be backed up and upgraded."""
import argparse, hashlib, json, shutil
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def normalized_digest(p):
    return hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument('target',type=Path); p.add_argument('--template',choices=['python','rag','enterprise'],default='python')
    p.add_argument('--apply',action='store_true'); p.add_argument('--upgrade',action='store_true')
    a=p.parse_args(); t=a.target.resolve()
    if t==ROOT or ROOT in t.parents or t in ROOT.parents: p.error('Choose separate project')
    files={Path('AGENTS.md'):ROOT/'AGENTS.md',Path('opencode.json'):ROOT/'opencode.json',Path('.aadf/context.md'):ROOT/'templates'/f'{a.template}.md',Path('.aadf/.gitignore'):ROOT/'templates/state.gitignore'}
    files.update({Path('.aadf/tools')/x.name:x for x in (ROOT/'tools').glob('*.py') if x.name in ('aadf.py','context.py','dashboard.py','runtime_check.py','orchestrator.py')})
    files.update({x.relative_to(ROOT):x for x in (ROOT/'.opencode').rglob('*.md')})
    files[Path('.aadf/README.md')]=ROOT/'docs/PROJECT_FA.md'
    files[Path('.aadf/ORCHESTRATION.md')]=ROOT/'docs/ORCHESTRATION_FA.md'
    hashes={}
    for inventory in ('v01_hashes.json','v02_hashes.json'):
        for key,value in json.loads((ROOT/'tools'/inventory).read_text()).items():
            hashes.setdefault(key,set()).add(value)
    def known(out,dest):
        return bool({digest(out),normalized_digest(out)} & hashes.get(dest.as_posix(),set()))
    plan=[]
    for dest,src in sorted(files.items()):
        out=t/dest
        if not out.resolve().is_relative_to(t) or out.is_symlink() or any(q.is_symlink() for q in out.parents if q!=t and t in q.parents): p.error(f'Unsafe destination {dest}')
        if not out.exists(): action='CREATE'
        elif not out.is_file(): action='CONFLICT'
        elif digest(src)==digest(out): action='UNCHANGED'
        elif a.upgrade and known(out,dest): action='UPGRADE'
        else: action='KEEP existing (manual merge)'
        plan.append((action,dest,src)); print(action,dest)
    if any(x[0]=='CONFLICT' for x in plan): p.error('Resolve conflicts first; no changes made')
    if a.apply:
        backup=t/'.aadf'/'backups'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        if not backup.resolve().is_relative_to(t) or any(x.is_symlink() for x in (backup.parent,backup.parent.parent)):
            p.error('Unsafe backup path')
        for action,dest,src in plan:
            out=t/dest
            if action=='CREATE':
                out.parent.mkdir(parents=True,exist_ok=True)
                with out.open('xb') as f: f.write(src.read_bytes())
            elif action=='UPGRADE':
                if not known(out,dest): raise RuntimeError(f'Changed during install: {out}')
                b=backup/dest; b.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(out,b)
                temp=out.with_name(out.name+'.aadf-new')
                with temp.open('xb') as f: f.write(src.read_bytes())
                temp.replace(out)
        if backup.exists(): print('Backups:',backup)
    print('Applied' if a.apply else 'Dry run; repeat with --apply')
    print('Review KEEP entries. Merge instructions/permissions manually; never overwrite custom files. Existing DB is preserved.')
if __name__=='__main__': main()
