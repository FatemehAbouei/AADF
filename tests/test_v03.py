import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
ROOT=Path(__file__).resolve().parents[1]
class Orchestration(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
        self.project=self.base/"project (test)"
        self.call(ROOT/"tools/install.py",self.project,"--apply")
        self.tools=self.project/".aadf/tools"
        self.tracker("add","Approved task","--acceptance","All tests and independent reviews pass")
        self.testdir=self.project/"tests";self.testdir.mkdir()
        self.test=self.testdir/"test_sample.py"
        self.write_test(True)
        self.plan=self.project/"plan.json"
        self.plan.write_text(json.dumps({"scope":"Sample test application","acceptance":["Tests pass"],"task_ids":[1],"verification":[["python","-B","-m","unittest","discover","-s","tests","-v"]]}),encoding="utf-8")
    def tearDown(self):
        self.temp.cleanup()
    def call(self,script,*args,ok=True):
        p=subprocess.run([sys.executable,str(script),*map(str,args)],cwd=self.base,capture_output=True,text=True)
        self.assertEqual(p.returncode==0,ok,p.stdout+"\n"+p.stderr)
        return p.stdout
    def tracker(self,*args,ok=True):
        return self.call(self.tools/"aadf.py",*args,ok=ok)
    def orch(self,*args,ok=True):
        text=self.call(self.tools/"orchestrator.py",*args,ok=ok)
        return json.loads(text) if text else None
    def write_test(self,passed):
        self.test.write_text("import unittest\nclass Test(unittest.TestCase):\n def test_value(self): self.assertTrue("+str(passed)+")\n",encoding="utf-8")
    def start(self,*args):
        return self.orch("start","Approved goal","--plan",self.plan,*args)
    def approve(self,r):
        return self.orch("approve",r["id"],"--hash",r["plan_hash"])
    def implemented(self):
        return self.orch("implemented",1,"--note","Actual fixture test file")
    def review_data(self,verdict="pass",duplicate=False):
        f=self.project/"reviews.json"
        rows=[{"role":role,"verdict":verdict if role=="security" else "pass","invocation":"mock-review-"+str(0 if duplicate else i),"evidence":"Simulated review evidence for test only"} for i,role in enumerate(("tester","reviewer","security","documentation"))]
        f.write_text(json.dumps(rows),encoding="utf-8");return f
    def test_read_only_without_db(self):
        self.assertEqual(self.orch("list"),[])
        self.assertFalse((self.project/".aadf/orchestrator.sqlite3").exists())
    def test_full_success(self):
        r=self.start()
        self.assertEqual(r["phase"],"awaiting_approval")
        self.orch("implemented",1,"--note","premature",ok=False)
        self.orch("approve",1,"--hash","wrong",ok=False)
        self.approve(r)
        self.assertEqual(self.implemented()["phase"],"verification")
        v=self.orch("verify",1)
        self.assertEqual(v["run"]["phase"],"review")
        self.assertEqual(v["results"][0]["exit_code"],0)
        self.assertIn("Ran 1 test",v["results"][0]["tail"])
        self.orch("review",1,"--file",self.review_data(duplicate=True),ok=False)
        self.assertEqual(self.orch("review",1,"--file",self.review_data())["phase"],"finalize")
        self.orch("complete",1,"--note","not yet",ok=False)
        self.tracker("status",1,"done","--note","fixture test output")
        self.assertEqual(self.orch("complete",1,"--note","accepted")["phase"],"done")
        self.assertIn("verification",[x["kind"] for x in self.orch("history",1)])
    def test_corrective_retry_and_exhaustion(self):
        r=self.start("--max-retries",1);self.approve(r)
        self.write_test(False)
        self.implemented();v=self.orch("verify",1)
        self.assertEqual(v["run"]["phase"],"implementation")
        self.assertNotEqual(v["results"][0]["exit_code"],0)
        self.assertEqual(v["run"]["retries"],1)
        self.implemented();v=self.orch("verify",1)
        self.assertEqual(v["run"]["phase"],"blocked")
        self.assertEqual(v["run"]["retries"],1)
        self.orch("resume",1,"--note","try to override",ok=False)
    def test_repair_after_actual_failure(self):
        self.approve(self.start())
        self.write_test(False);self.implemented()
        self.assertEqual(self.orch("verify",1)["run"]["phase"],"implementation")
        self.write_test(True);self.implemented()
        self.assertEqual(self.orch("verify",1)["run"]["phase"],"review")
        self.assertEqual(self.orch("review",1,"--file",self.review_data("fail"))["phase"],"implementation")
        self.implemented();self.orch("verify",1)
        self.assertEqual(self.orch("review",1,"--file",self.review_data())["phase"],"finalize")
    def test_unavailable_review_blocks_then_resume(self):
        self.approve(self.start());self.implemented();self.orch("verify",1)
        self.assertEqual(self.orch("review",1,"--file",self.review_data("unavailable"))["phase"],"blocked")
        self.assertEqual(self.orch("resume",1,"--note","Agent now available")["phase"],"review")
        self.assertEqual(self.orch("review",1,"--file",self.review_data())["phase"],"finalize")
        self.assertEqual(self.orch("rework",1,"--note","Source changed after test")["phase"],"implementation")
    def test_manual_gate_and_step_budget(self):
        self.approve(self.start("--mode","manual","--max-steps",1))
        self.orch("implemented",1,"--note","no approval",ok=False)
        self.orch("allow",1,"--note","user approved implementation")
        self.implemented()
        v=self.orch("verify",1)
        self.assertEqual(v["phase"],"blocked")
        self.assertIn("budget",v["reason"])
    def test_duplicate_run_and_block_resume(self):
        self.approve(self.start())
        self.orch("start","duplicate","--plan",self.plan,ok=False)
        self.assertEqual(self.orch("block",1,"--note","Awaiting user decision")["phase"],"blocked")
        self.assertEqual(self.orch("resume",1,"--note","User resolved decision")["phase"],"implementation")
        self.assertEqual(self.orch("cancel",1,"--note","User cancelled")["phase"],"cancelled")
        self.assertEqual(self.start()["id"],2)
    def test_zero_discovery_cannot_pass(self):
        self.test.unlink()
        self.approve(self.start());self.implemented()
        v=self.orch("verify",1)
        self.assertNotEqual(v["run"]["phase"],"review")
        self.assertIn("zero tests",v["results"][0]["error"])
    def test_recover_interrupted_verification(self):
        self.approve(self.start());self.implemented()
        # Simulate interruption, explicitly close DB before deleting project.
        path=self.project/".aadf/orchestrator.sqlite3"
        with closing(sqlite3.connect(path)) as db,db:
            db.execute("UPDATE runs SET phase='verifying' WHERE id=1")
        self.orch("verify",1,ok=False)
        self.orch("cancel",1,"--note","not yet",ok=False)
        self.assertEqual(self.orch("recover",1,"--note","Fixture process confirmed stopped")["phase"],"blocked")
        self.assertEqual(self.orch("resume",1,"--note","Approved restart")["phase"],"verification")
    def test_dashboard_run_status_and_escaping(self):
        r=self.orch("start","<script>alert(1)</script>","--plan",self.plan)
        self.approve(r)
        output=Path(self.call(self.tools/"dashboard.py").strip())
        page=output.read_text(encoding="utf-8")
        self.assertIn("Orchestration runs",page)
        self.assertIn("implementation",page)
        self.assertNotIn("<script>",page)
        self.assertIn("&lt;script&gt;",page)
    def test_shell_reject(self):
        data=json.loads(self.plan.read_text());data["verification"]=[["cmd","/c","echo test"]]
        self.plan.write_text(json.dumps(data))
        self.orch("start","Unsafe test","--plan",self.plan,ok=False)
    def test_read_status_does_not_change_tracker(self):
        before=(self.project/".aadf/tasks.sqlite3").read_bytes()
        self.approve(self.start());self.implemented();self.orch("verify",1)
        self.orch("status",1)
        self.assertEqual((self.project/".aadf/tasks.sqlite3").read_bytes(),before)
if __name__=="__main__":unittest.main()
