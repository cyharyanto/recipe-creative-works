#!/usr/bin/env python3
"""Story-pass review: each frame with a level grid beside a 1:1 crop of its sharpest region.

usage: review_sheet.py RENDER_DIR OUT_DIR

The sharpest region is the 6x6 tile with the highest variance of the Laplacian. If it lands on
fabric, stone or background instead of the main subject's face, inspect the face yourself: crop
it from the file at the size people will view and judge whether it is sharp enough. Low scores
also come from smooth content (white garments), so a score is a flag, never a verdict.
Writes OUT_DIR/review_NN.jpg (3 frames per sheet) and prints the scores.
"""
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling helpers, also under python -I
from PIL import Image, ImageDraw
from common import RENDER_EXT, load_font

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
font = load_font(22)
names = sorted(n for n in os.listdir(src) if n.lower().endswith(RENDER_EXT))
RH, FW, CW, per = 620, 930, 620, 3
for s in range(0, len(names), per):
    sheet = Image.new('RGB', (FW + CW + 20, per * (RH + 34)), (30, 30, 30)); d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names[s:s + per]):
        im = Image.open(os.path.join(src, n)).convert('RGB')
        small = im.copy(); small.thumbnail((1600, 1600))
        g = np.asarray(small.convert('L')).astype(np.float32); H, W = g.shape
        best, tile = -1.0, (0, 0)
        for r in range(6):
            for c in range(6):
                v = cv2.Laplacian(g[r * H // 6:(r + 1) * H // 6, c * W // 6:(c + 1) * W // 6], cv2.CV_32F).var()
                if v > best:
                    best, tile = float(v), (c, r)
        y0 = i * (RH + 34)
        fr = im.copy(); fr.thumbnail((FW, RH)); gd = ImageDraw.Draw(fr)
        for k in range(1, 10):
            gd.line([(fr.width * k / 10, 0), (fr.width * k / 10, fr.height)], fill=(0, 255, 255), width=1)
        for k in range(1, 8):
            gd.line([(0, fr.height * k / 8), (fr.width, fr.height * k / 8)], fill=(0, 255, 255), width=1)
        sheet.paste(fr, (0, y0 + 34))
        FWd, FHd = im.size
        cx, cy = int((tile[0] + 0.5) * FWd / 6), int((tile[1] + 0.5) * FHd / 6)
        x0 = min(max(0, cx - CW // 2), max(0, FWd - CW)); yy = min(max(0, cy - RH // 2), max(0, FHd - RH))
        sheet.paste(im.crop((x0, yy, x0 + CW, yy + RH)), (FW + 20, y0 + 34))
        d.text((6, y0 + 6), f'{os.path.splitext(n)[0]}   sharpest tile {best:.0f}  (right: 1:1 crop there)', fill='white', font=font)
        print(f'{n:40s} sharpest-tile {best:7.0f} at {tile}')
    sheet.save(os.path.join(out, f'review_{s // per:02d}.jpg'), quality=85)
