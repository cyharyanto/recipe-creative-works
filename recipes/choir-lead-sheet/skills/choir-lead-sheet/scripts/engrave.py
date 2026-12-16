#!/usr/bin/env python3
"""Engrave a LilyPond file into a new version folder: PDF plus page previews.

usage: engrave.py SCORE.ly OUT_DIR [--preview-dpi N]

Fails (exit 1) on any LilyPond warning or error, for example a failed bar check or a slur
that cannot end, so a sheet with a problem is never delivered as finished. LilyPond drops
extra lyric syllables silently; numbered_to_ly.py checks syllables before this step.
Writes OUT_DIR/<name>.pdf, the MIDI file LilyPond plays from the score when the score asks for
one (numbered_to_ly.py's output does), and, when pdftoppm is installed, OUT_DIR/<name>-preview-<page>.png
for looking at the result. Refuses an OUT_DIR that already holds files: each version gets a
new folder, so earlier versions survive for comparison. Reads SCORE.ly only.
"""
import argparse, glob, os, re, shutil, subprocess, sys


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('score'); p.add_argument('out_dir')
    p.add_argument('--preview-dpi', type=int, default=110)
    a = p.parse_args(argv)
    if not os.path.isfile(a.score):
        sys.exit(f'refusing: {a.score} is not a file')
    if os.path.isdir(a.out_dir) and os.listdir(a.out_dir):
        sys.exit(f'refusing: {a.out_dir} already holds files; use a new folder for each version')
    engrave(a.score, a.out_dir, a.preview_dpi)


def engrave(score, out_dir, preview_dpi=110):
    """Engrave SCORE.ly into out_dir (which the caller has checked); exit on any LilyPond problem."""
    lilypond = shutil.which('lilypond')
    if not lilypond:
        sys.exit('FAIL: lilypond is not installed (https://lilypond.org/download.html)')
    os.makedirs(out_dir, exist_ok=True)
    name = os.path.splitext(os.path.basename(score))[0]
    target = os.path.join(out_dir, name)
    run = subprocess.run([lilypond, '-o', target, score], capture_output=True, text=True)
    log = run.stdout + run.stderr
    problems = [l for l in log.splitlines() if re.search(r'\b(warning|error)\b', l, re.I)]
    for l in problems:
        print(l)
    if run.returncode or problems or not os.path.isfile(target + '.pdf'):
        sys.exit('FAIL: LilyPond reported problems (above); fix the source and engrave to a new folder')
    if shutil.which('pdftoppm'):
        subprocess.run(['pdftoppm', '-r', str(preview_dpi), '-png', target + '.pdf',
                        target + '-preview'], check=True)
        pages = len(glob.glob(target + '-preview*.png'))
        print(f'OK: {target}.pdf, {pages} page(s); previews {target}-preview-*.png')
    else:
        print(f'OK: {target}.pdf (install poppler-utils for page previews)')
    for midi in glob.glob(target + '.mid*'):
        print(f'OK: {midi}, the tune and chords to listen to')


if __name__ == '__main__':
    main()
