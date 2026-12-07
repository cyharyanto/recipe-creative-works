import os, subprocess, sys

SCRIPTS = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'skills', 'photo-set-editing', 'scripts'))
sys.path.insert(0, SCRIPTS)


def run(script, *args):
    """Run a helper script as a person would, and return (exit code, combined output)."""
    p = subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *map(str, args)],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr
