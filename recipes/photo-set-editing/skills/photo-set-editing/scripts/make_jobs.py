#!/usr/bin/env python3
"""Build render jobs (Camera Raw settings per output) from a project file, for photoshop/batch.jsx.

usage: make_jobs.py PROJECT_JSON OUT_JSX [--only NAME ...] [--output-dir PATH]

PROJECT_JSON (see assets/project.example.json):
  work_dir     folder of working COPIES, as the editor sees it (never the originals)
  output_dir   where JPEGs go (a new folder per version)
  look         Camera Raw settings shared by every photo
  devices      per device (camera model): sensor_px [unrotated width, height] and settings
               (for example one fixed white balance per device)
  photos       in story order: file, device, orientation (EXIF 1/3/6/8), aspect ("3:2" or "4:5"),
               optional crop [cx, cy, scale] on the UPRIGHT image (0..1, scale of the largest
               crop of that aspect), optional settings (per-photo overrides), optional suffix
               (to render the same file twice, for example "close-up")

Settings precedence: look < device settings < photo settings < crop.
Output names: "NN - <file stem>[ (suffix)]" in story order.
"""
import argparse, json, os, re, sys


def crop_box(sensor_w, sensor_h, orientation, aspect, cx, cy, scale):
    """Camera Raw crop fractions in UNROTATED sensor space for a crop described on the upright image."""
    uw, uh = (sensor_h, sensor_w) if orientation in (6, 8) else (sensor_w, sensor_h)
    a = {'3:2': 1.5, '4:5': 0.8, '1:1': 1.0, '16:9': 16 / 9}[aspect]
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


def build(project, only=None, output_dir=None):
    work = project['work_dir'].rstrip('/\\') + '/'
    jobs = []
    for i, p in enumerate(project['photos'], 1):
        stem = os.path.splitext(p['file'])[0]
        if only and stem not in only and p['file'] not in only:
            continue
        dev = project['devices'][p['device']]
        w, h = dev['sensor_px']
        if not (w and h):
            sys.exit(f"device {p['device']}: set sensor_px before making jobs")
        props = dict(project.get('look', {}))
        props.update(dev.get('settings', {}))
        props.update(p.get('settings', {}))
        cx, cy, sc = p.get('crop', [0.5, 0.5, 1.0])
        props.update(crop_box(w, h, p.get('orientation', 1), p.get('aspect', '3:2'), cx, cy, sc))
        name = f'{i:02d} - {stem}' + (f" ({p['suffix']})" if p.get('suffix') else '')
        jobs.append({'raw': work + p['file'], 'name': name, 'props': props})
    return jobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project'); ap.add_argument('out_jsx')
    ap.add_argument('--only', nargs='*'); ap.add_argument('--output-dir')
    a = ap.parse_args()
    project = json.load(open(a.project))
    out = a.output_dir or project.get('output_dir')
    if not out:
        sys.exit('no output_dir: set it in the project or pass --output-dir')
    if re.search(r'(?i)original', out):
        print('warning: output_dir mentions "original"; make sure it is not the source folder', file=sys.stderr)
    jobs = build(project, set(a.only) if a.only else None)
    with open(a.out_jsx, 'w') as f:
        f.write('var OUTDIR = ' + json.dumps(out) + ';\n')
        f.write('var JOBS = ' + json.dumps(jobs, indent=0) + ';\n')
    print(f'{len(jobs)} jobs -> {a.out_jsx}')


if __name__ == '__main__':
    main()
