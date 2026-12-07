#!/usr/bin/env python3
"""Contact sheets in shooting order, with hints for spotting bursts and near-duplicates.

usage: contact_sheets.py PREVIEW_DIR OUT_DIR [--project project.json] [--per-sheet 9]

PREVIEW_DIR: images named <stem>.jpg (for example from preview_extract.py).
Order: capture time from --project (photos[].time, as written by inventory.py), else file name.
Each label shows: index, name, time, seconds since the previous frame ("+Ns") and a perceptual
difference to the previous frame ("d" from a 256-bit perceptual hash: under about 40 means
nearly the same picture). Frames close in time and in "d" are a burst: keep the one with the
sharpest faces and best expression. The hints only point; you decide by looking.
Writes OUT_DIR/sheet_NN.jpg and OUT_DIR/cull_stats.csv.
"""
import argparse, csv, json, os
from datetime import datetime
import imagehash
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('preview_dir'); ap.add_argument('out_dir')
ap.add_argument('--project'); ap.add_argument('--per-sheet', type=int, default=9)
a = ap.parse_args()
os.makedirs(a.out_dir, exist_ok=True)

times = {}
if a.project:
    with open(a.project) as f:
        for p in json.load(f)['photos']:
            try:
                times[os.path.splitext(p['file'])[0]] = datetime.strptime(p['time'], '%Y:%m:%d %H:%M:%S')
            except (KeyError, ValueError):
                pass
names = [n for n in os.listdir(a.preview_dir) if n.lower().endswith(('.jpg', '.jpeg', '.png'))]
stem = lambda n: os.path.splitext(n)[0]
names.sort(key=lambda n: (times.get(stem(n), datetime.max), n))

rows, prev = [], None
for n in names:
    with Image.open(os.path.join(a.preview_dir, n)) as im:
        im = im.convert('RGB')
        r = {'name': stem(n), 'img': im.copy(), 'hash': imagehash.phash(im, hash_size=16), 'time': times.get(stem(n))}
    r['dt'] = (r['time'] - prev['time']).total_seconds() if prev and r['time'] and prev['time'] else None
    r['d'] = (r['hash'] - prev['hash']) if prev else None
    rows.append(r); prev = r

with open(os.path.join(a.out_dir, 'cull_stats.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['index', 'name', 'time', 'seconds_since_previous', 'hash_distance_previous'])
    for i, r in enumerate(rows):
        w.writerow([i, r['name'], r['time'] or '', r['dt'] if r['dt'] is not None else '', r['d'] if r['d'] is not None else ''])

try:
    font = ImageFont.truetype('DejaVuSans-Bold.ttf', 20)
except OSError:
    font = ImageFont.load_default()
cols, cell, per = 3, 640, a.per_sheet
for s in range(0, len(rows), per):
    chunk = rows[s:s + per]
    sheet = Image.new('RGB', (cols * cell, ((len(chunk) + cols - 1) // cols) * (cell + 34)), 'white')
    d = ImageDraw.Draw(sheet)
    for j, r in enumerate(chunk):
        im = r['img']; im.thumbnail((cell - 8, cell - 8))
        x, y = (j % cols) * cell, (j // cols) * (cell + 34)
        sheet.paste(im, (x + (cell - im.width) // 2, y + 34 + (cell - 8 - im.height) // 2))
        label = f"#{s + j} {r['name']}" + (f" {r['time']:%H:%M:%S}" if r['time'] else '')
        if r['dt'] is not None:
            label += f" +{r['dt']:.0f}s"
        if r['d'] is not None:
            label += f" d{r['d']}"
        d.text((x + 6, y + 6), label, fill='black', font=font)
    sheet.save(os.path.join(a.out_dir, f'sheet_{s // per:02d}.jpg'), quality=85)
print(f'{len(rows)} frames -> {(len(rows) + per - 1) // per} sheets in {a.out_dir}')
