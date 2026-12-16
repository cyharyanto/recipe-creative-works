#!/usr/bin/env python3
"""Cut a score image into magnified, overlapping tiles for proofreading octave dots and beams.

usage: proof_tiles.py SCORE_IMAGE OUT_DIR [--rows N] [--columns N] [--scale S] [--overlap F]

  --rows     horizontal bands (default: one per 120 source pixels, at least 1)
  --columns  vertical slices per band (default 2)
  --scale    magnification (default 3)
  --overlap  share of each tile repeated in its neighbours (default 0.4), so a dot or beam line
             at a tile's edge appears whole in the next tile

Small dots above and below numbers decide the octave; at screen size they vanish or merge
with underlines. Read every tile, and re-cut with more rows when a line is split.
Writes tiles r01c1.png, r01c2.png ... into OUT_DIR. Refuses an OUT_DIR that holds files or
lies in the image's own folder (the source folder stays untouched). Reads the image only.
"""
import argparse, os, sys
from PIL import Image


def tile_boxes(size, n, overlap):
    """n overlapping intervals that cover 0..size."""
    if n <= 1:
        return [(0, size)]
    step = size / (n - 1 + 1 / (1 - overlap))
    length = step / (1 - overlap)
    return [(int(round(i * step)), min(size, int(round(i * step + length)))) for i in range(n)]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('image'); p.add_argument('out_dir')
    p.add_argument('--rows', type=int); p.add_argument('--columns', type=int, default=2)
    p.add_argument('--scale', type=float, default=3.0); p.add_argument('--overlap', type=float, default=0.4)
    a = p.parse_args(argv)
    if not 0 <= a.overlap < 0.9:
        sys.exit('refusing: --overlap must be between 0 and 0.9')
    src_dir = os.path.dirname(os.path.realpath(a.image))
    out = os.path.realpath(a.out_dir)
    if out == src_dir or out.startswith(src_dir + os.sep):
        sys.exit('refusing: write tiles outside the folder that holds the score image')
    if os.path.isdir(out) and os.listdir(out):
        sys.exit(f'refusing: {a.out_dir} already holds files; use a new folder')
    im = Image.open(a.image).convert('L')
    w, h = im.size
    rows = a.rows or max(1, round(h / 120))
    os.makedirs(out, exist_ok=True)
    count = 0
    for r, (y0, y1) in enumerate(tile_boxes(h, rows, a.overlap), 1):
        for c, (x0, x1) in enumerate(tile_boxes(w, a.columns, a.overlap), 1):
            t = im.crop((x0, y0, x1, y1))
            t = t.resize((max(1, int(t.width * a.scale)), max(1, int(t.height * a.scale))), Image.LANCZOS)
            t.save(os.path.join(out, f'r{r:02d}c{c}.png'))
            count += 1
    print(f'{count} tiles ({rows} rows x {a.columns} columns, x{a.scale:g}) -> {a.out_dir}')


if __name__ == '__main__':
    main()
