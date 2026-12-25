"""Offline dashboard. No network assets; escaped task content."""
import argparse, html, json
from pathlib import Path
from aadf import root_path,database,read_state,STATES,ready
from orchestrator import state_path,read_db
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=root_path());a=p.parse_args()
    path=database(a.root); tasks=read_state(path)
    body=''.join(f'<tr><td>{r["id"]}</td><td>{html.escape(r["title"])}</td><td>{html.escape(r["state"])}</td><td>{html.escape(", ".join(map(str,r["dependencies"])))}</td><td>{html.escape(r["acceptance"])}</td><td>{html.escape(r["note"])}</td></tr>' for r in tasks)
    cards=''.join(f'<div class="tile"><b>{sum(t["state"]==s for t in tasks)}</b><span>{s}</span></div>' for s in STATES)
    pct=round(100*sum(t['state']=='done' for t in tasks)/len(tasks)) if tasks else 0
    with read_db(state_path(a.root.resolve())) as db:
        runs=[dict(row) for row in db.execute("SELECT id,goal,phase,retries,max_retries,steps,max_steps,reason FROM runs ORDER BY id DESC")] if db else []
    run_rows=''.join(f'<tr><td>{r["id"]}</td><td>{html.escape(r["goal"])}</td><td>{html.escape(r["phase"])}</td><td>{r["retries"]}/{r["max_retries"]}</td><td>{r["steps"]}/{r["max_steps"]}</td><td>{html.escape(r["reason"])}</td></tr>' for r in runs)
    run_section=f'<h2>Orchestration runs</h2><section><table><thead><tr><th>ID</th><th>Goal</th><th>Phase</th><th>Retries</th><th>Steps</th><th>Blocker</th></tr></thead><tbody>{run_rows}</tbody></table></section>' if runs else '<h2>Orchestration runs</h2><p>No runs yet.</p>'
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AADF project progress</title><style>body{{font:16px system-ui;margin:0;background:#f4f6fa;color:#192438}}main{{max-width:1100px;margin:40px auto;padding:24px}}.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}}.tile,table{{background:white;border:1px solid #dbe0e9;border-radius:12px}}.tile{{padding:20px}}b{{display:block;font-size:32px}}span{{color:#64748b}}progress{{width:100%;height:18px;accent-color:#287c68}}table{{border-collapse:collapse;width:100%;margin-top:24px}}td,th{{text-align:left;padding:12px;border-bottom:1px solid #e6e9ef;overflow-wrap:anywhere}}section{{overflow-x:auto}}@media(max-width:600px){{.grid{{grid-template-columns:repeat(2,1fr)}}}}</style><main><h1>AADF project progress</h1><p>{len(tasks)} tasks · {pct}% complete · {len(ready(tasks))} ready</p><div class="grid">{cards}</div><p><progress value="{pct}" max="100"></progress></p><section><table><thead><tr><th>ID</th><th>Task</th><th>Status</th><th>Dependencies</th><th>Acceptance criteria</th><th>Evidence</th></tr></thead><tbody>{body}</tbody></table></section>{run_section}</main></html>'''
    out=path.parent/'dashboard.html'
    if out.is_symlink() or not out.resolve().is_relative_to(a.root.resolve()): p.error('Unsafe dashboard path')
    out.parent.mkdir(exist_ok=True)
    # Unique output avoids replacing unrelated existing HTML.
    from datetime import datetime,timezone
    out=out.with_name('dashboard-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.html')
    with out.open('x',encoding='utf-8') as f:f.write(page)
    print(out)
if __name__=='__main__':main()
