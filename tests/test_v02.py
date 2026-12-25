from contextlib import closing
import hashlib, json, os, sqlite3, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import context

class Integration(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
        self.project=self.base/'project (test)'
        self.project.mkdir()
    def tearDown(self): self.temp.cleanup()
    def cmd(self,script,*args,cwd=None,ok=True):
        r=subprocess.run([sys.executable,str(script),*map(str,args)],cwd=cwd or self.base,capture_output=True,text=True)
        self.assertEqual(r.returncode==0,ok,r.stdout+'\n'+r.stderr)
        return r.stdout
    def install(self,*args):
        return self.cmd(ROOT/'tools/install.py',self.project,*args)
    def tracker(self,*args,ok=True):
        return self.cmd(self.project/'.aadf/tools/aadf.py',*args,ok=ok,cwd=self.base)
    def test_read_only_no_file_and_anchor(self):
        self.install('--apply')
        r=json.loads(self.tracker('report'))
        self.assertEqual(r['tasks'],[])
        self.assertFalse((self.project/'.aadf/tasks.sqlite3').exists())
        self.assertFalse((self.base/'.aadf').exists())
        self.assertEqual(self.tracker('add','one').strip(),'1')
        self.assertTrue((self.project/'.aadf/tasks.sqlite3').exists())
        self.assertEqual(json.loads(self.tracker('report'))['counts']['todo'],1)
        self.assertFalse((self.base/'.aadf').exists())
    def test_dependencies_history(self):
        self.install('--apply')
        self.tracker('add','first','--acceptance','unit tests')
        self.tracker('add','second','--depends','1','--acceptance','CLI works')
        self.tracker('add','bad','--depends','99',ok=False)
        self.tracker('status','2','doing',ok=False)
        self.tracker('status','2','done','--note','not enough',ok=False)
        self.tracker('status','1','done',ok=False)
        self.tracker('status','1','done','--note','verified')
        self.assertEqual([x['id'] for x in json.loads(self.tracker('ready'))],[2])
        self.tracker('status','2','doing')
        self.tracker('status','1','todo',ok=False)
        self.tracker('status','2','done','--note','test output')
        self.assertEqual(json.loads(self.tracker('report'))['counts']['done'],2)
        self.assertEqual(len(json.loads(self.tracker('history'))),5)
    def test_legacy_db_migration(self):
        self.install('--apply')
        dbpath=self.project/'.aadf/tasks.sqlite3'
        with closing(sqlite3.connect(dbpath)) as d, d:
            d.execute('CREATE TABLE tasks(id INTEGER PRIMARY KEY, title TEXT NOT NULL, state TEXT NOT NULL, note TEXT NOT NULL, updated TEXT NOT NULL)')
            d.executemany('INSERT INTO tasks VALUES(?,?,?,?,?)',[(i,f'T{i}','todo','old evidence','old time') for i in range(1,8)])
        before=dbpath.read_bytes()
        r=json.loads(self.tracker('report'))
        self.assertEqual(len(r['tasks']),7)
        self.assertEqual(dbpath.read_bytes(),before)
        self.tracker('status','1','doing')
        r=json.loads(self.tracker('report'))
        self.assertEqual(len(r['tasks']),7)
        self.assertEqual(r['tasks'][1]['note'],'old evidence')
        self.assertEqual(r['tasks'][1]['updated'],'old time')
    def test_configure_existing_dependencies(self):
        self.install('--apply')
        self.tracker('add','legacy task')
        self.tracker('add','second')
        self.tracker('configure','2','--depends','1','--acceptance','verified CLI')
        self.tracker('configure','1','--depends','2',ok=False)
        self.tracker('status','2','doing',ok=False)
        r=json.loads(self.tracker('report'))
        self.assertEqual(r['tasks'][1]['dependencies'],[1])
        self.assertEqual(r['tasks'][1]['acceptance'],'verified CLI')
    def test_preservation_upgrade(self):
        # The exact original tracker is a test fixture, copied from the released archive.
        old=ROOT/'tests/fixtures/v01_aadf.py'
        path=self.project/'.aadf/tools/aadf.py';path.parent.mkdir(parents=True)
        path.write_bytes(old.read_bytes())
        db=path.parents[1]/'tasks.sqlite3';db.write_bytes(b'preserve data')
        (self.project/'AGENTS.md').write_text('custom user instructions',encoding='utf-8')
        original=path.read_bytes()
        self.install('--upgrade')
        self.assertEqual(path.read_bytes(),original)
        result=self.install('--upgrade','--apply')
        self.assertIn('UPGRADE',result)
        self.assertNotEqual(path.read_bytes(),original)
        self.assertEqual(db.read_bytes(),b'preserve data')
        self.assertEqual((self.project/'AGENTS.md').read_text(),'custom user instructions')
        backups=list((self.project/'.aadf/backups').rglob('aadf.py'))
        self.assertEqual(len(backups),1)
        self.assertEqual(backups[0].read_bytes(),original)
        self.install('--upgrade','--apply')
        self.assertEqual(len(list((self.project/'.aadf/backups').rglob('aadf.py'))),1)
    def test_context_metadata_and_secret_exclusion(self):
        self.install('--apply')
        (self.project/'app.py').write_text('password = "fake secret"\nprint(123)',encoding='utf-8')
        (self.project/'.env').write_text('secret=abc',encoding='utf-8')
        (self.project/'secrets.json').write_text('{"value":"hidden"}',encoding='utf-8')
        (self.project/'huge.py').write_text('x'*30000,encoding='utf-8')
        tool=self.project/'.aadf/tools/context.py'
        out=Path(self.cmd(tool).strip())
        self.assertFalse((out/'SOURCE_SELECTED.txt').exists())
        out=Path(self.cmd(tool,'--include-source','--include','*.py').strip())
        s=(out/'SOURCE_SELECTED.txt').read_text()
        self.assertNotIn('fake secret',s);self.assertIn('[REDACTED]',s)
        self.assertNotIn('huge.py',s)
        idx=json.loads((out/'index.json').read_text())
        self.assertNotIn('.env',[x['path'] for x in idx])
        self.assertTrue((self.project/'AGENTS.md').exists())
        self.assertTrue((self.project/'.opencode').exists())
        self.cmd(tool,'--graphify',ok=False)
        self.cmd(tool,'--gitingest','--include-source','--allow-external',ok=False)
    def test_git_ignore(self):
        if not context.shutil.which('git'): self.skipTest('git unavailable')
        subprocess.run(['git','init','-q',str(self.project)],check=True)
        (self.project/'.gitignore').write_text('ignored.py\n')
        (self.project/'ignored.py').write_text('hidden')
        (self.project/'main.py').write_text('visible')
        idx,_,mode,_,_=context.snapshot(self.project,True,[],10,1000,100)
        self.assertEqual(mode,'git')
        self.assertEqual([r['path'] for r in idx],['main.py'])
        alias = self.project / '..' / self.project.name
        idx,_,mode,_,_=context.snapshot(alias,True,[],10,1000,100)
        self.assertEqual(mode,'git')
        self.assertEqual([r['path'] for r in idx],['main.py'])
    def test_external_stage_contract(self):
        from types import SimpleNamespace
        output=self.base/'outputs'; output.mkdir()
        a=SimpleNamespace(gitingest=True,graphify=True,python=sys.executable,timeout=10)
        calls=[]
        def fake(cmd,stage,log,timeout):
            self.assertNotEqual(stage,self.project)
            self.assertEqual((stage/'app.py').read_bytes(),b'print(1)')
            self.assertFalse((stage/'.env').exists())
            calls.append(cmd)
            log.write_text('mocked')
            if 'extract' in cmd:
                (stage/'graphify-out').mkdir()
                (stage/'graphify-out'/'graph.html').write_text('mock graph')
            return 0
        with patch.object(context,'invoke',side_effect=fake):
            r=context.external_tools(a,{Path('app.py'):b'print(1)'},output)
        self.assertEqual(len(r),5)
        self.assertEqual(len(calls),5)
        self.assertTrue((output/'graphify-out/graph.html').exists())
        self.assertFalse(any('install' in c for c in calls))
    def test_dashboard_escape(self):
        self.install('--apply')
        self.tracker('add','<script>alert(1)</script>')
        out=Path(self.cmd(self.project/'.aadf/tools/dashboard.py').strip())
        page=out.read_text()
        self.assertNotIn('<script>',page);self.assertIn('&lt;script&gt;',page)
    def test_missing_agent_detected(self):
        self.install('--apply')
        (self.project/'.opencode/agents/aadf-reviewer.md').unlink()
        self.cmd(self.project/'.aadf/tools/runtime_check.py',ok=False)
if __name__=='__main__': unittest.main()
