#!/usr/bin/env python3
"""Compare the same objects in two images (for example one scene photographed by two cameras).

usage: compare_regions.py REFERENCE.jpg OTHER.jpg REGIONS_JSON

REGIONS_JSON: {"name": {"ref": [l, t, r, b], "other": [l, t, r, b]}, ...}, boxes in fractions of
each image, placed on the same physical object (a white garment, a face, a coloured band).
Prints per region the differences OTHER - REFERENCE in L*, a*, b*, chroma and hue, and dE.
As a rough guide, dE below about 2 to 3 is hard to see side by side.
"""
import os, json, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling helpers, also under python -I
from common import delta_e, load_rgb, region_lab


def compare(ref_path, other_path, regions):
    ref, other = load_rgb(ref_path), load_rgb(other_path)
    out = {}
    for name, boxes in regions.items():
        u, v = region_lab(ref, boxes['ref']), region_lab(other, boxes['other'])
        cu, cv = np.hypot(u[1], u[2]), np.hypot(v[1], v[2])
        hu, hv = np.degrees(np.arctan2(u[2], u[1])), np.degrees(np.arctan2(v[2], v[1]))
        out[name] = {'dL': float(v[0] - u[0]), 'da': float(v[1] - u[1]), 'db': float(v[2] - u[2]),
                     'dC': float(cv - cu), 'dHue': float((hv - hu + 180) % 360 - 180), 'dE': delta_e(u, v)}
    return out


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    with open(sys.argv[3]) as f:
        regions = json.load(f)
    for name, d in compare(sys.argv[1], sys.argv[2], regions).items():
        print(f"{name:16s} dL {d['dL']:+5.1f}  da {d['da']:+5.1f}  db {d['db']:+5.1f}  "
              f"dC {d['dC']:+5.1f}  dHue {d['dHue']:+5.0f}  dE {d['dE']:4.1f}")


if __name__ == '__main__':
    main()
