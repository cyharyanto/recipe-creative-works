#!/usr/bin/env python3
"""Inventory a folder of photos from their metadata and write a starter project file.

usage: inventory.py PHOTO_DIR PROJECT_JSON [--work-dir PATH_AS_SEEN_BY_EDITOR] [--output-dir PATH]

Reads capture time, camera model, ISO, exposure and orientation (EXIF) with exifread; sorts by
capture time; groups devices by camera model. Writes PROJECT_JSON (refuses to overwrite) with every
photo listed, so you can then delete rejects, set aspects and crops, and fill per-device settings.
Prints a summary table. Reads files only.
"""
import argparse, json, os, sys
from collections import Counter
import exifread

EXT = ('.dng', '.cr2', '.cr3', '.nef', '.arw', '.raf', '.rw2', '.orf', '.pef', '.jpg', '.jpeg', '.tif', '.tiff', '.heic')
ORIENT = {'Horizontal (normal)': 1, 'Rotated 90 CW': 6, 'Rotated 90 CCW': 8, 'Rotated 180': 3}

ap = argparse.ArgumentParser()
ap.add_argument('photo_dir'); ap.add_argument('project_json')
ap.add_argument('--work-dir', default=None, help='folder of working copies, as the editor will see it')
ap.add_argument('--output-dir', default=None)
a = ap.parse_args()
if os.path.exists(a.project_json):
    sys.exit(f'refusing to overwrite {a.project_json}')

photos = []
for n in sorted(os.listdir(a.photo_dir)):
    if not n.lower().endswith(EXT):
        continue
    with open(os.path.join(a.photo_dir, n), 'rb') as f:
        t = exifread.process_file(f, details=False)
    g = lambda k: str(t.get(k, '')).strip()
    photos.append({
        'file': n,
        'time': g('EXIF DateTimeOriginal'),
        'device': g('Image Model') or 'unknown',
        'iso': g('EXIF ISOSpeedRatings'),
        'shutter': g('EXIF ExposureTime'),
        'aperture': g('EXIF FNumber'),
        'orientation': ORIENT.get(g('Image Orientation'), 1),
        'aspect': '3:2',
    })
photos.sort(key=lambda p: p['time'])
devices = Counter(p['device'] for p in photos)
project = {
    'work_dir': a.work_dir or a.photo_dir,
    'output_dir': a.output_dir or '',
    'look': {},
    'devices': {d: {'sensor_px': [0, 0], 'settings': {}} for d in devices},
    'photos': photos,
}
with open(a.project_json, 'w') as f:
    json.dump(project, f, indent=1)
print(f'{len(photos)} photos; devices: ' + ', '.join(f'{d} x{c}' for d, c in devices.items()))
for p in photos:
    print(f"{p['time']}  {p['file']:16s} {p['device']:14s} ISO {p['iso']:>5s}  {p['shutter']:>6s}  orient {p['orientation']}")
print(f'wrote {a.project_json}: fill devices[].sensor_px (unrotated width, height) before making jobs')
