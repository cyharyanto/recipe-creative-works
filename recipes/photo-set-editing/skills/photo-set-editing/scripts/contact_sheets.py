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
import os, sys, argparse, csv, json
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling helpers, also under python -I
import imagehash
from PIL import Image, ImageDraw
from common import load_font

COLS, CELL = 3, 640


def capture_times(project_path):
    times = {}
    if project_path:
        with open(project_path) as f:
            for p in json.load(f)['photos']:
                try:
                    times[os.path.splitext(p['file'])[0]] = datetime.strptime(p['time'], '%Y:%m:%d %H:%M:%S')
                except (KeyError, ValueError):
                    pass
    return times


def ordered(names, times):
    """Shooting order: by capture time when known, then by name."""
    return sorted(names, key=lambda n: (times.get(os.path.splitext(n)[0], datetime.max), n))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('preview_dir'); ap.add_argument('out_dir')
    ap.add_argument('--project'); ap.add_argument('--per-sheet', type=int, default=9)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    times = capture_times(a.project)
    names = ordered([n for n in os.listdir(a.preview_dir) if n.lower().endswith(('.jpg', '.jpeg', '.png'))], times)

    rows, prev = [], None
    for n in names:
        stem = os.path.splitext(n)[0]
        with Image.open(os.path.join(a.preview_dir, n)) as im:
            im = im.convert('RGB')
            h = imagehash.phash(im, hash_size=16)
            im.thumbnail((CELL - 8, CELL - 8))          # keep only what the sheet needs in memory
            r = {'name': stem, 'img': im, 'hash': h, 'time': times.get(stem)}
        r['dt'] = (r['time'] - prev['time']).total_seconds() if prev and r['time'] and prev['time'] else None
        r['d'] = (r['hash'] - prev['hash']) if prev else None
        rows.append(r); prev = r

    with open(os.path.join(a.out_dir, 'cull_stats.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['index', 'name', 'time', 'seconds_since_previous', 'hash_distance_previous'])
        for i, r in enumerate(rows):
            w.writerow([i, r['name'], r['time'] or '', '' if r['dt'] is None else r['dt'], '' if r['d'] is None else r['d']])

    font, per = load_font(20), a.per_sheet
    for s in range(0, len(rows), per):
        chunk = rows[s:s + per]
        sheet = Image.new('RGB', (COLS * CELL, ((len(chunk) + COLS - 1) // COLS) * (CELL + 34)), 'white')
        d = ImageDraw.Draw(sheet)
        for j, r in enumerate(chunk):
            im = r['img']
            x, y = (j % COLS) * CELL, (j // COLS) * (CELL + 34)
            sheet.paste(im, (x + (CELL - im.width) // 2, y + 34 + (CELL - 8 - im.height) // 2))
            label = f"#{s + j} {r['name']}" + (f" {r['time']:%H:%M:%S}" if r['time'] else '')
            if r['dt'] is not None:
                label += f" +{r['dt']:.0f}s"
            if r['d'] is not None:
                label += f" d{r['d']}"
            d.text((x + 6, y + 6), label, fill='black', font=font)
        sheet.save(os.path.join(a.out_dir, f'sheet_{s // per:02d}.jpg'), quality=85)
    print(f'{len(rows)} frames -> {(len(rows) + per - 1) // per} sheets in {a.out_dir}')


if __name__ == '__main__':
    main()
