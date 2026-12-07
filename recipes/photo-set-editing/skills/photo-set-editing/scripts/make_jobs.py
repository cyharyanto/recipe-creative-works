#!/usr/bin/env python3
"""Build render jobs (Camera Raw settings per output) from a project file, for photoshop/batch.jsx.

usage: make_jobs.py PROJECT_JSON OUT_JSX [--only NAME ...] [--output-dir PATH]

PROJECT_JSON (see assets/project.example.json):
  source_dir   the ORIGINALS, as the editor sees them (required; jobs inside it are refused)
  work_dir     folder of working COPIES, as the editor sees it (must differ from source_dir)
  output_dir   where JPEGs go: a NEW folder per version (batch.jsx refuses a folder that has files)
  look         Camera Raw settings shared by every photo
  devices      per device (camera model): sensor_px [unrotated width, height] and settings
               (for example one fixed white balance per device)
  photos       in story order: file, device, orientation (EXIF 1, 6 or 8; 3 is untested and needs
               "allow_orientation_3": true in the project), aspect ("3:2", "4:5", "1:1" or "16:9"),
               optional crop [cx, cy, scale] on the UPRIGHT image (0..1, scale of the largest crop of
               that aspect), optional settings (per-photo overrides), optional suffix (to render the
               same file twice, for example "close-up")

Only RAW files are supported: Camera Raw settings are not applied when Photoshop opens JPEG, TIFF or
HEIC directly. Settings precedence: look < device settings < photo settings < crop.
Output names: "NN - <file stem>[ (suffix)]" in story order.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling helpers, also under python -I
from common import RAW_EXT
ASPECTS = {'3:2': 1.5, '4:5': 0.8, '1:1': 1.0, '16:9': 16 / 9}


def crop_box(sensor_w, sensor_h, orientation, aspect, cx, cy, scale):
    """Camera Raw crop fractions in UNROTATED sensor space for a crop described on the upright image."""
    if orientation not in (1, 3, 6, 8):
        raise ValueError(f'EXIF orientation {orientation} (mirrored) is not supported')
    uw, uh = (sensor_h, sensor_w) if orientation in (6, 8) else (sensor_w, sensor_h)
    a = ASPECTS[aspect]
    if uw < uh and aspect == '3:2':
        a = 2 / 3                                  # vertical frame: 2:3
    cw, ch = (uw, uw / a) if uw / a <= uh else (uh * a, uh)
    fw, fh = cw * scale / uw, ch * scale / uh
    uL = min(max(0.0, cx - fw / 2), 1 - fw)
    vT = min(max(0.0, cy - fh / 2), 1 - fh)
    uR, vB = uL + fw, vT + fh
    if orientation == 8:
        L, R, T, B = 1 - vB, 1 - vT, uL, uR
    elif orientation == 6:
        L, R, T, B = vT, vB, 1 - uR, 1 - uL
    elif orientation == 3:                         # derived by symmetry; NOT tested on real files yet
        L, R, T, B = 1 - uR, 1 - uL, 1 - vB, 1 - vT
    else:
        L, R, T, B = uL, uR, vT, vB
    return {'HasCrop': 'True', 'CropLeft': round(L, 5), 'CropTop': round(T, 5), 'CropRight': round(R, 5),
            'CropBottom': round(B, 5), 'CropAngle': 0, 'CropConstrainToWarp': 1}


def norm(path):
    return path.replace('\\', '/').rstrip('/').lower()


def inside(path, folder):
    p, f = norm(path), norm(folder)
    return p == f or p.startswith(f + '/')


def check_folders(project, out):
    src, work = project.get('source_dir'), project.get('work_dir')
    if not src or not work:
        sys.exit('project needs both source_dir (originals) and work_dir (copies)')
    if inside(work, src) or inside(src, work):
        sys.exit('refusing: work_dir and source_dir overlap; jobs must run on copies, never on originals')
    if inside(out, src) or inside(out, work):
        sys.exit('refusing: output_dir must be a new folder outside source_dir and work_dir')


def build(project, only=None):
    work = project['work_dir'].rstrip('/\\') + '/'
    names = {os.path.splitext(p['file'])[0] for p in project['photos']} | {p['file'] for p in project['photos']}
    if only is not None:
        if not only:
            sys.exit('--only was given without file names; refusing to build the whole set by accident')
        unknown = sorted(set(only) - names)
        if unknown:
            sys.exit(f'--only names not in the project: {", ".join(unknown)}')
    jobs = []
    for i, p in enumerate(project['photos'], 1):
        stem = os.path.splitext(p['file'])[0]
        if only is not None and stem not in only and p['file'] not in only:
            continue
        if not p['file'].lower().endswith(RAW_EXT):
            sys.exit(f"{p['file']}: not a RAW file; Camera Raw settings would be silently ignored")
        orientation = p.get('orientation', 1)
        if orientation == 3 and not project.get('allow_orientation_3'):
            sys.exit(f"{p['file']}: orientation 3 crop mapping is untested; set allow_orientation_3 to accept")
        dev = project['devices'][p['device']]
        w, h = dev['sensor_px']
        if not (w and h):
            sys.exit(f"device {p['device']}: set sensor_px before making jobs")
        props = dict(project.get('look', {}))
        props.update(dev.get('settings', {}))
        props.update(p.get('settings', {}))
        cx, cy, sc = p.get('crop', [0.5, 0.5, 1.0])
        try:
            props.update(crop_box(w, h, orientation, p.get('aspect', '3:2'), cx, cy, sc))
        except (ValueError, KeyError) as e:
            sys.exit(f"{p['file']}: {e}")
        name = f'{i:02d} - {stem}' + (f" ({p['suffix']})" if p.get('suffix') else '')
        jobs.append({'raw': work + p['file'], 'name': name, 'props': props})
    return jobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project'); ap.add_argument('out_jsx')
    ap.add_argument('--only', nargs='*'); ap.add_argument('--output-dir')
    a = ap.parse_args()
    with open(a.project) as f:
        project = json.load(f)
    out = a.output_dir or project.get('output_dir')
    if not out:
        sys.exit('no output_dir: set it in the project or pass --output-dir')
    check_folders(project, out)
    jobs = build(project, set(a.only) if a.only is not None else None)
    with open(a.out_jsx, 'w') as f:
        f.write('var SOURCE_DIR = ' + json.dumps(project['source_dir']) + ';\n')
        f.write('var OUTDIR = ' + json.dumps(out) + ';\n')
        f.write('var JOBS = ' + json.dumps(jobs, indent=0) + ';\n')
    print(f'{len(jobs)} jobs -> {a.out_jsx}')


if __name__ == '__main__':
    main()
