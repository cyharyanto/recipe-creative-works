#!/usr/bin/env python3
"""Measure each rendered photo's whites, the physically consistent anchor of a set.

usage: measure_whites.py RENDER_DIR [--target-L 88] [--target-a 1.5] [--target-b 7]

'Whites' = the least chromatic 35% of the brightest 15% of (unclipped) pixels: plaster walls,
white garments, paper. Reports their median CIELAB L*, a*, b* per photo, the clipping share,
and the spread across the set. A frame far from the targets is a candidate for correction;
a frame whose whites are genuinely lit by coloured light (for example a brick wall) may be right
as it is. Numbers bring a set close; the final match is judged by eye.
"""
import sys, argparse, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling helpers, also under python -I
from colour import RENDER_EXT, load_rgb, srgb_to_lab


def whites(path):
    px = load_rgb(path, 1200)
    lab = srgb_to_lab(px).reshape(-1, 3)
    L, A, B = lab[:, 0], lab[:, 1], lab[:, 2]
    C = np.hypot(A, B)
    clip = float((px.max(-1) >= 0.985).mean() * 100)
    bright = (L >= np.percentile(L, 85)) & (L < 97)
    if bright.sum() < 500:
        return None
    sel = np.where(bright)[0][C[bright] <= np.percentile(C[bright], 35)]
    return tuple(float(np.median(v[sel])) for v in (L, A, B)) + (clip, float(np.median(L)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('render_dir')
    ap.add_argument('--target-L', type=float, default=88.0)
    ap.add_argument('--target-a', type=float, default=1.5)
    ap.add_argument('--target-b', type=float, default=7.0)
    a = ap.parse_args()
    targets, tolerances = (a.target_L, a.target_a, a.target_b), (2.0, 1.2, 1.2)
    rows = []
    print(f"{'photo':40s} whiteL    a*     b*  clip%  medianL")
    for n in sorted(os.listdir(a.render_dir)):
        if not n.lower().endswith(RENDER_EXT):
            continue
        m = whites(os.path.join(a.render_dir, n))
        if m is None:
            print(f'{n:40s} no usable whites'); continue
        wL, wA, wB, clip, medL = m
        off = any(abs(v - t) >= tol for v, t, tol in zip((wL, wA, wB), targets, tolerances))
        print(f"{n:40s} {wL:6.1f} {wA:+6.1f} {wB:+6.1f} {clip:6.1f} {medL:8.1f}{'  *' if off else ''}")
        rows.append((wL, wA, wB))
    if len(rows) > 1:
        sd = np.std(np.array(rows), 0)
        print(f'spread of whites (sd): L* {sd[0]:.2f}  a* {sd[1]:.2f}  b* {sd[2]:.2f}   (* = off target)')


if __name__ == '__main__':
    main()
