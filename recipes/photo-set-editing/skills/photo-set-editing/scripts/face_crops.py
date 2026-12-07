#!/usr/bin/env python3
"""Crop each frame's main subject at 1:1 from the files people will actually see.

usage: face_crops.py SHARE_DIR POINTS_JSON OUT_DIR [--size 420]

POINTS_JSON: {"id": [cx, cy], ...}: the centre of the main subject's face (or gesture) in
fractions of the image, where id matches a file name without extension exactly or at its end
after a non-alphanumeric character (as in scene_strips.py). Run it on the sharing-size outputs,
not full resolution: the question is whether the subject looks sharp at the size people view.
Writes OUT_DIR/faces_NN.jpg, 8 crops per sheet, each labelled.
"""
import argparse, json, os, sys
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('share_dir'); ap.add_argument('points'); ap.add_argument('out_dir')
ap.add_argument('--size', type=int, default=420)
a = ap.parse_args()
os.makedirs(a.out_dir, exist_ok=True)
with open(a.points) as f:
    points = json.load(f)
files = sorted(n for n in os.listdir(a.share_dir) if n.lower().endswith(('.jpg', '.jpeg', '.png', '.tif', '.tiff')))


def find(key):
    for n in files:
        stem = os.path.splitext(n)[0]
        if stem == key or (stem.endswith(key) and not stem[-len(key) - 1].isalnum()):
            return n
    return None


try:
    font = ImageFont.truetype('DejaVuSans-Bold.ttf', 18)
except OSError:
    font = ImageFont.load_default()
S, tiles = a.size, []
for key, (cx, cy) in points.items():
    n = find(key)
    if not n:
        print(f'{key}: no matching file', file=sys.stderr); continue
    with Image.open(os.path.join(a.share_dir, n)) as im:
        im = im.convert('RGB'); W, H = im.size
        x0 = int(min(max(0, cx * W - S / 2), max(0, W - S))); y0 = int(min(max(0, cy * H - S / 2), max(0, H - S)))
        t = im.crop((x0, y0, x0 + S, y0 + S))
    d = ImageDraw.Draw(t); d.rectangle((0, 0, S, 24), fill=(0, 0, 0)); d.text((4, 3), os.path.splitext(n)[0], fill='yellow', font=font)
    tiles.append(t)
for i in range(0, len(tiles), 8):
    group = tiles[i:i + 8]
    sheet = Image.new('RGB', (4 * (S + 10), 2 * (S + 10)), (30, 30, 30))
    for j, t in enumerate(group):
        sheet.paste(t, ((j % 4) * (S + 10), (j // 4) * (S + 10)))
    sheet.save(os.path.join(a.out_dir, f'faces_{i // 8:02d}.jpg'), quality=92)
print(f'{len(tiles)} crops -> {a.out_dir}')
