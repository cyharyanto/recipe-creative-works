#!/usr/bin/env python3
"""Package each skill as a ZIP ready to upload to an app (for example Claude's Customize > Skills).

usage: scripts/package_skills.py [OUT_DIR]    (default: dist)

Each ZIP contains the skill folder itself at the top level (<skill>/SKILL.md ...), as the apps
expect. Python caches are left out. Refuses to overwrite an existing ZIP.
"""
import glob, os, sys, zipfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'dist'))
os.makedirs(out, exist_ok=True)
made = 0
for skill_md in sorted(glob.glob(os.path.join(root, 'recipes', '*', 'skills', '*', 'SKILL.md'))):
    skill_dir = os.path.dirname(skill_md)
    name = os.path.basename(skill_dir)
    target = os.path.join(out, f'{name}.zip')
    if os.path.exists(target):
        sys.exit(f'refusing to overwrite {target}')
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for here, dirs, files in os.walk(skill_dir):
            dirs[:] = [d for d in dirs if d != '__pycache__']
            for f in sorted(files):
                if f.endswith('.pyc'):
                    continue
                full = os.path.join(here, f)
                z.write(full, os.path.join(name, os.path.relpath(full, skill_dir)))
    made += 1
    print(f'{target}')
print(f'{made} skill package(s)')
