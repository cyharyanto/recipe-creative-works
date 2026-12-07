#!/usr/bin/env python3
"""Inventory a folder of photos from their metadata and write a starter project file.

usage: inventory.py PHOTO_DIR PROJECT_JSON --source-dir PATH --work-dir PATH [--output-dir PATH]

PHOTO_DIR is read only (it may be the originals or the copies). --source-dir and --work-dir are
the originals and the working copies as the EDITOR sees them (for example a Windows path); both
are required so the project can never point the editor at the originals by default.

Reads capture time, camera model, ISO, exposure and orientation (EXIF) with exifread; sorts by
capture time; groups devices by camera model. Writes PROJECT_JSON (refuses to overwrite) with every
photo listed, so you can then delete rejects, set aspects and crops, and fill per-device settings.
"""
import argparse, json, os, sys
from collections import Counter
import exifread
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling helpers, also under python -I
from common import RAW_EXT

PHOTO_EXT = RAW_EXT + ('.jpg', '.jpeg', '.tif', '.tiff', '.heic')

ap = argparse.ArgumentParser()
ap.add_argument('photo_dir'); ap.add_argument('project_json')
ap.add_argument('--source-dir', required=True, help='the originals, as the editor will see them')
ap.add_argument('--work-dir', required=True, help='the working copies, as the editor will see them')
ap.add_argument('--output-dir', default='')
a = ap.parse_args()
if os.path.exists(a.project_json):
    sys.exit(f'refusing to overwrite {a.project_json}')
if a.source_dir.replace('\\', '/').rstrip('/').lower() == a.work_dir.replace('\\', '/').rstrip('/').lower():
    sys.exit('refusing: --work-dir must be a folder of copies, not the originals')


def tag(t, key):
    return str(t.get(key, '')).strip()


photos, odd = [], []
for n in sorted(os.listdir(a.photo_dir)):
    if not n.lower().endswith(PHOTO_EXT):
        continue
    with open(os.path.join(a.photo_dir, n), 'rb') as f:
        t = exifread.process_file(f, details=False)
    o = t.get('Image Orientation')
    orientation = int(o.values[0]) if o is not None and o.values else 1
    if orientation not in (1, 6, 8):
        odd.append(f'{n} (orientation {orientation})')
    photos.append({
        'file': n,
        'time': tag(t, 'EXIF DateTimeOriginal'),
        'device': tag(t, 'Image Model') or 'unknown',
        'iso': tag(t, 'EXIF ISOSpeedRatings'),
        'shutter': tag(t, 'EXIF ExposureTime'),
        'aperture': tag(t, 'EXIF FNumber'),
        'orientation': orientation,
        'aspect': '3:2',
    })
photos.sort(key=lambda p: p['time'])
devices = Counter(p['device'] for p in photos)
project = {
    'source_dir': a.source_dir,
    'work_dir': a.work_dir,
    'output_dir': a.output_dir,
    'look': {},
    'devices': {d: {'sensor_px': [0, 0], 'settings': {}} for d in devices},
    'photos': photos,
}
with open(a.project_json, 'w') as f:
    json.dump(project, f, indent=1)
print(f'{len(photos)} photos; devices: ' + ', '.join(f'{d} x{c}' for d, c in devices.items()))
for p in photos:
    print(f"{p['time']}  {p['file']:16s} {p['device']:14s} ISO {p['iso']:>5s}  {p['shutter']:>6s}  orient {p['orientation']}")
if odd:
    print('WARNING: orientations other than 1, 6, 8 need checking before cropping: ' + ', '.join(odd))
print(f'wrote {a.project_json}: fill devices[].sensor_px (unrotated width, height) before making jobs')
