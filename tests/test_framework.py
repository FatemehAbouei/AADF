import unittest, tempfile, subprocess, sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
    def run_tool(self,name,*args,ok=True):
        r=subprocess.run([sys.executable,str(ROOT/'tools'/name),*map(str,args)],capture_output=True,text=True)
        self.assertEqual(r.returncode==0,ok,r.stderr); return r.stdout
    def test_install(self):
        with tempfile.TemporaryDirectory() as d:
            t=Path(d)/'project (1)'; self.run_tool('install.py',t); self.assertFalse(t.exists())
            self.run_tool('install.py',t,'--apply','--template','rag'); self.assertTrue((t/'.opencode/skills/aadf-rag-development/SKILL.md').exists())
            (t/'AGENTS.md').write_text('existing'); self.run_tool('install.py',t,'--apply'); self.assertEqual((t/'AGENTS.md').read_text(),'existing')
    def test_tasks(self):
        with tempfile.TemporaryDirectory() as d:
            self.run_tool('aadf.py','--root',d,'add','test'); self.run_tool('aadf.py','--root',d,'status',1,'done',ok=False)
            self.run_tool('aadf.py','--root',d,'status',1,'done','--note','verified'); self.assertEqual(json.loads(self.run_tool('aadf.py','--root',d,'report'))['counts']['done'],1)
    def test_config(self):
        self.run_tool('check.py')
if __name__=='__main__': unittest.main()
