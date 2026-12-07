#!/usr/bin/env python3
"""Measure each rendered photo's whites, the physically consistent anchor of a set.

usage: measure_whites.py RENDER_DIR [--target-L 88] [--target-a 1.5] [--target-b 7]

'Whites' = the least chromatic 35% of the brightest 15% of (unclipped) pixels: plaster walls,
white garments, paper. Reports their median CIELAB L*, a*, b* per photo, the clipping share,
and the spread across the set. A frame far from the targets is a candidate for correction;
a frame whose whites are genuinely lit by coloured light (for example a brick wall) may be right
as it is. Numbers bring a set close; the final match is judged by eye.
"""
import argparse, os
import numpy as np
from PIL import Image


def srgb_to_lab(a):
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]], np.float32)
    xyz = lin @ M.T / np.array([0.95047, 1.0, 1.08883], np.float32)
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


ap = argparse.ArgumentParser()
ap.add_argument('render_dir')
ap.add_argument('--target-L', type=float, default=88.0)
ap.add_argument('--target-a', type=float, default=1.5)
ap.add_argument('--target-b', type=float, default=7.0)
a = ap.parse_args()

rows = []
print(f"{'photo':40s} whiteL    a*     b*  clip%  medianL")
for n in sorted(os.listdir(a.render_dir)):
    if not n.lower().endswith(('.jpg', '.jpeg', '.png', '.tif', '.tiff')):
        continue
    im = Image.open(os.path.join(a.render_dir, n)).convert('RGB'); im.thumbnail((1200, 1200))
    px = np.asarray(im).astype(np.float32) / 255
    lab = srgb_to_lab(px).reshape(-1, 3)
    L, A, B = lab[:, 0], lab[:, 1], lab[:, 2]
    C = np.hypot(A, B)
    clip = float((px.max(-1) >= 0.985).mean() * 100)
    bright = (L >= np.percentile(L, 85)) & (L < 97)
    if bright.sum() < 500:
        print(f'{n:40s} no usable whites'); continue
    sel = np.where(bright)[0][C[bright] <= np.percentile(C[bright], 35)]
    wL, wA, wB = (float(np.median(v[sel])) for v in (L, A, B))
    flag = '' if (abs(wL - a.target_L) < 2 and abs(wA - a.target_a) < 1.2 and abs(wB - a.target_b) < 1.2) else '  *'
    print(f'{n:40s} {wL:6.1f} {wA:+6.1f} {wB:+6.1f} {clip:6.1f} {float(np.median(L)):8.1f}{flag}')
    rows.append((wL, wA, wB))
if len(rows) > 1:
    sd = np.std(np.array(rows), 0)
    print(f'spread of whites (sd): L* {sd[0]:.2f}  a* {sd[1]:.2f}  b* {sd[2]:.2f}   (* = off target)')
