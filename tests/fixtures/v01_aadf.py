import argparse, json, sqlite3, sys
from pathlib import Path
from datetime import datetime, timezone

def main():
    p=argparse.ArgumentParser(description="Local AADF task tracker")
    p.add_argument('--root',type=Path,default=Path.cwd())
    sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('add'); a.add_argument('title')
    a=sub.add_parser('status'); a.add_argument('id',type=int); a.add_argument('state',choices=['todo','doing','blocked','done']); a.add_argument('--note',default='')
    sub.add_parser('list'); sub.add_parser('report')
    args=p.parse_args(); folder=args.root.resolve()/'.aadf'; folder.mkdir(exist_ok=True)
    with sqlite3.connect(folder/'tasks.sqlite3') as db:
        db.execute('CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT NOT NULL, state TEXT NOT NULL, note TEXT NOT NULL, updated TEXT NOT NULL)')
        now=datetime.now(timezone.utc).isoformat()
        if args.cmd=='add':
            if not args.title.strip(): p.error('empty title')
            cur=db.execute('INSERT INTO tasks(title,state,note,updated) VALUES(?,?,?,?)',(args.title,'todo','',now)); print(cur.lastrowid)
        elif args.cmd=='status':
            if args.state=='done' and not args.note.strip(): p.error('done requires evidence in --note')
            cur=db.execute('UPDATE tasks SET state=?,note=?,updated=? WHERE id=?',(args.state,args.note,now,args.id))
            if not cur.rowcount: p.error('unknown task')
        else:
            db.row_factory=sqlite3.Row
            rows=[dict(x) for x in db.execute('SELECT * FROM tasks ORDER BY id')]
            print(json.dumps(rows if args.cmd=='list' else {'counts':{s:sum(x['state']==s for x in rows) for s in ['todo','doing','blocked','done']},'tasks':rows},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
