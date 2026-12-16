import os, subprocess, sys

SKILL = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'skills', 'choir-lead-sheet'))
SCRIPTS = os.path.join(SKILL, 'scripts')
sys.path.insert(0, SCRIPTS)
NUMBERED = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'skills', 'choir-numbered-score'))
NUMBERED_SCRIPTS = os.path.join(NUMBERED, 'scripts')
sys.path.append(NUMBERED_SCRIPTS)


def run(script, *args, scripts=SCRIPTS):
    """Run a helper script as a person would, and return (exit code, combined output)."""
    p = subprocess.run([sys.executable, os.path.join(scripts, script), *map(str, args)],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr
