#!/usr/bin/env python3
"""Crop each frame's main subject at 1:1 from the files people will actually see.

usage: face_crops.py SHARE_DIR POINTS_JSON OUT_DIR [--size 420]

POINTS_JSON: {"id": [cx, cy], ...}: the centre of the main subject's face (or gesture) in
fractions of the image; ids match file names as in common.match_id ("0357" matches
"29 - DSC_0357", not "DSC_10357"). Run it on the sharing-size outputs, not full resolution: the
question is whether the subject looks sharp at the size people view. Writes OUT_DIR/faces_NN.jpg,
8 labelled crops per sheet.
"""
import os, sys, argparse, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling helpers, also under python -I
from PIL import Image, ImageDraw
from common import RENDER_EXT, load_font, match_id


def crop_box(width, height, cx, cy, size):
    """A size x size box centred on (cx, cy) fractions, kept inside the image."""
    x0 = int(min(max(0, cx * width - size / 2), max(0, width - size)))
    y0 = int(min(max(0, cy * height - size / 2), max(0, height - size)))
    return x0, y0, x0 + size, y0 + size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('share_dir'); ap.add_argument('points'); ap.add_argument('out_dir')
    ap.add_argument('--size', type=int, default=420)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    with open(a.points) as f:
        points = json.load(f)
    files = sorted(n for n in os.listdir(a.share_dir) if n.lower().endswith(RENDER_EXT))
    font, S, tiles = load_font(18), a.size, []
    for key, (cx, cy) in points.items():
        n = next((n for n in files if match_id(os.path.splitext(n)[0], key)), None)
        if not n:
            print(f'{key}: no matching file', file=sys.stderr); continue
        with Image.open(os.path.join(a.share_dir, n)) as im:
            t = im.convert('RGB').crop(crop_box(im.width, im.height, cx, cy, S))
        d = ImageDraw.Draw(t); d.rectangle((0, 0, S, 24), fill=(0, 0, 0))
        d.text((4, 3), os.path.splitext(n)[0], fill='yellow', font=font)
        tiles.append(t)
    for i in range(0, len(tiles), 8):
        sheet = Image.new('RGB', (4 * (S + 10), 2 * (S + 10)), (30, 30, 30))
        for j, t in enumerate(tiles[i:i + 8]):
            sheet.paste(t, ((j % 4) * (S + 10), (j // 4) * (S + 10)))
        sheet.save(os.path.join(a.out_dir, f'faces_{i // 8:02d}.jpg'), quality=92)
    print(f'{len(tiles)} crops -> {a.out_dir}')


if __name__ == '__main__':
    main()
