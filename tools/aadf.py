"""AADF local tracker; old v0.1 database schema is upgraded only on writes."""
import argparse
import json
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

STATES = ('todo', 'doing', 'blocked', 'done')
SCHEMA = """CREATE TABLE IF NOT EXISTS tasks(
 id INTEGER PRIMARY KEY, title TEXT NOT NULL, state TEXT NOT NULL,
 note TEXT NOT NULL, updated TEXT NOT NULL)"""
def root_path():
    here = Path(__file__).resolve()
    # installed: PROJECT/.aadf/tools/aadf.py; mother: AADF/tools/aadf.py
    return here.parents[2] if here.parents[1].name == '.aadf' else here.parents[1]

def database(root):
    root = root.resolve()
    if not root.is_dir():
        raise ValueError(f'Project root does not exist: {root}')
    folder = root / '.aadf'
    path = folder / 'tasks.sqlite3'
    if folder.is_symlink() or path.is_symlink() or not path.resolve().is_relative_to(root):
        raise ValueError('Unsafe state path')
    return path

def migrate(db):
    db.execute(SCHEMA)
    columns = {r[1] for r in db.execute('PRAGMA table_info(tasks)')}
    for name in ('dependencies', 'acceptance'):
        if name not in columns:
            db.execute(f"ALTER TABLE tasks ADD COLUMN {name} TEXT NOT NULL DEFAULT '{'[]' if name == 'dependencies' else ''}'")
    db.execute('CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, task_id INTEGER NOT NULL, action TEXT NOT NULL, state TEXT NOT NULL, note TEXT NOT NULL, updated TEXT NOT NULL)')

def rows(db):
    db.row_factory = sqlite3.Row
    result = []
    for row in db.execute('SELECT * FROM tasks ORDER BY id'):
        x = dict(row)
        x['dependencies'] = json.loads(x.get('dependencies', '[]'))
        x.setdefault('acceptance', '')
        result.append(x)
    return result

def read_state(path, history=False):
    if not path.exists():
        return []
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as db:
        table = 'events' if history else 'tasks'
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone():
            return []
        if history:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute('SELECT * FROM events ORDER BY id')]
        return rows(db)

def ready(tasks):
    done = {x['id'] for x in tasks if x['state']=='done'}
    return [x for x in tasks if x['state']=='todo' and set(x['dependencies']) <= done]

def main():
    p = argparse.ArgumentParser(description='AADF task tracker v0.2')
    p.add_argument('--root', type=Path, default=root_path(), help='Explicit project root override')
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('add')
    a.add_argument('title'); a.add_argument('--depends', default=''); a.add_argument('--acceptance', default=''); a.add_argument('--note', default='')
    a = sub.add_parser('status')
    a.add_argument('id', type=int); a.add_argument('state', choices=STATES); a.add_argument('--note', default='')
    a = sub.add_parser('configure', help='Set structured metadata on an existing task')
    a.add_argument('id', type=int); a.add_argument('--depends'); a.add_argument('--acceptance'); a.add_argument('--note', default='')
    for cmd in ('list','report','ready','history','where'):
        sub.add_parser(cmd)
    args = p.parse_args()
    try:
        path = database(args.root)
        if args.cmd == 'where':
            print(path); return
        if args.cmd in ('list','report','ready','history'):
            data = read_state(path, args.cmd=='history')
            if args.cmd == 'report':
                data = {'database':str(path), 'counts':{s:sum(x['state']==s for x in data) for s in STATES}, 'ready':[x['id'] for x in ready(data)], 'tasks':data}
            elif args.cmd == 'ready':
                data = ready(data)
            print(json.dumps(data, ensure_ascii=False, indent=2)); return
        path.parent.mkdir(exist_ok=True)
        with closing(sqlite3.connect(path, timeout=15)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            migrate(db)
            now = datetime.now(timezone.utc).isoformat()
            current = {x['id']:x for x in rows(db)}
            if args.cmd == 'add':
                if not args.title.strip(): raise ValueError('Empty title')
                deps = sorted(set(int(x.strip()) for x in args.depends.split(',') if x.strip()))
                if any(x not in current for x in deps): raise ValueError('Unknown dependency ID')
                cur=db.execute('INSERT INTO tasks(title,state,note,updated,dependencies,acceptance) VALUES(?,?,?,?,?,?)',(args.title,'todo',args.note,now,json.dumps(deps),args.acceptance))
                tid=cur.lastrowid; state='todo'
            elif args.cmd == 'configure':
                tid=args.id
                if tid not in current: raise ValueError('Unknown task ID')
                if args.depends is None and args.acceptance is None: raise ValueError('Specify --depends or --acceptance')
                task=current[tid]; state=task['state']
                deps=task['dependencies'] if args.depends is None else sorted(set(int(x.strip()) for x in args.depends.split(',') if x.strip()))
                if any(x not in current for x in deps): raise ValueError('Unknown dependency ID')
                if state in ('doing','done') and any(current[d]['state']!='done' for d in deps): raise ValueError('Cannot attach incomplete dependencies to active/completed task')
                # A path from a proposed dependency back to this task is a cycle.
                pending=list(deps); seen=set()
                while pending:
                    visit=pending.pop()
                    if visit==tid: raise ValueError('Dependency cycle')
                    if visit not in seen:
                        seen.add(visit); pending.extend(current[visit]['dependencies'])
                acceptance=task['acceptance'] if args.acceptance is None else args.acceptance
                db.execute('UPDATE tasks SET dependencies=?,acceptance=?,updated=? WHERE id=?',(json.dumps(deps),acceptance,now,tid))
            else:
                tid=args.id; state=args.state
                if tid not in current: raise ValueError('Unknown task ID')
                if state=='done' and not args.note.strip(): raise ValueError('done requires evidence in --note')
                if state in ('doing','done') and any(current[d]['state']!='done' for d in current[tid]['dependencies']):
                    raise ValueError('Complete dependencies first')
                if state!='done' and current[tid]['state']=='done' and any(tid in x['dependencies'] and x['state'] in ('doing','done') for x in current.values()):
                    raise ValueError('Reset dependent tasks first')
                db.execute('UPDATE tasks SET state=?,note=?,updated=? WHERE id=?',(state,args.note,now,tid))
            db.execute('INSERT INTO events(task_id,action,state,note,updated) VALUES(?,?,?,?,?)',(tid,args.cmd,state,args.note,now))
        if args.cmd=='add': print(tid)
    except (ValueError, OSError, sqlite3.Error, KeyError) as e:
        p.exit(1,f'ERROR: {e}\n')

if __name__=='__main__': main()
