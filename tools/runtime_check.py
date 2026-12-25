"""Static project wiring and executable discovery, not a live model test."""
import argparse, json, re, shutil, subprocess
from pathlib import Path
from aadf import root_path

def check(root):
    errors=[]; notices=[]
    base=root/'.opencode'
    agents={p.stem for p in (base/'agents').glob('aadf-*.md')}
    commands=list((base/'commands').glob('aadf-*.md'))
    skills=list((base/'skills').glob('aadf-*/SKILL.md'))
    for p in [*(base/'agents').glob('aadf-*.md'),*commands,*skills]:
        s=p.read_text(encoding='utf-8-sig')
        if not s.startswith('---\n') or '\n---\n' not in s[4:]:
            errors.append(f'Invalid front matter: {p.name}'); continue
        header=s.split('---',2)[1]
        if not re.search(r'^description:\s*\S+',header,re.M): errors.append(f'Missing description: {p.name}')
        if p in commands:
            m=re.search(r'^agent:\s*(\S+)',header,re.M)
            if m and m[1].startswith('aadf-') and m[1] not in agents: errors.append(f'Unknown command agent: {p.name}: {m[1]}')
        if p in skills and not re.search(r'^name:\s*'+re.escape(p.parent.name)+r'\s*$',header,re.M): errors.append(f'Skill name mismatch: {p.parent.name}')
    for kind,found,minimum in [('agents',agents,12),('commands',commands,21),('skills',skills,14)]:
        print(kind,len(found))
        if len(found)<minimum: errors.append(f'Missing AADF {kind}')
    config=root/'opencode.json'
    if config.exists():
        try:
            d=json.loads(config.read_text(encoding='utf-8-sig'))
            if not isinstance(d,dict): errors.append('Config must be object')
            elif 'permission' not in d and 'permissions' not in d: notices.append('No explicit project permission rules; review manually')
        except (ValueError,OSError) as exc: notices.append(f'Cannot statically parse config (possibly JSONC): {exc}')
    else: notices.append('No opencode.json; review inherited config')
    for x in ('opencode','git','gitingest','graphify'):
        print(x,shutil.which(x) or 'not found')
    print('Not a live OpenCode permissions or discovery test.')
    for x in notices: print('WARNING:',x)
    for x in errors: print('ERROR:',x)
    return not errors

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=root_path());a=p.parse_args()
    raise SystemExit(0 if check(a.root.resolve()) else 1)
if __name__=='__main__':main()
