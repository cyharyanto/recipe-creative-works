#!/usr/bin/env python3
"""Measure how a device's white-balance controls move colour, and solve for a match.

usage: fit_wb.py REFERENCE.jpg REGIONS_JSON PROBE_RENDER ... [--use name ...]

Render one photo from the device to be matched at a small grid of Temperature and Tint values
(at least 3 renders, not all on one line; for example a 2x2 grid with variant_jobs.py). The
probe renders' file names must contain "Temperature=<value>" and "Tint=<value>", as variant_jobs.py
writes them. REGIONS_JSON places the same physical objects in the reference and in the probes
(see compare_regions.py). For each region, a* and b* are fitted as linear functions of
Temperature and Tint; the Temperature and Tint that best match the reference over all regions
are printed, with the predicted remaining difference per region.

Use regions that should match through white balance alone (white objects, neutral walls). If skin
still differs after the white balance matches, that is a difference in how the devices render
colour, to fix separately (for example with small hue adjustments), not by moving white balance.
"""
import os, argparse, json, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling helpers, also under python -I
from common import load_rgb, region_lab


def parse_setting(name, key):
    m = re.search(rf'{key}=(-?\d+(?:\.\d+)?)', name)
    if not m:
        raise ValueError(f'{name}: no {key}=<value> in the file name')
    return float(m.group(1))


def fit(reference, regions, probes, use=None):
    """reference: RGB array; probes: list of (temperature, tint, RGB array). Returns dict."""
    unknown = sorted(set(use or []) - set(regions))
    if unknown:
        raise ValueError(f'unknown region name(s): {", ".join(unknown)}')
    names = [n for n in regions if not use or n in use]
    if not names:
        raise ValueError('no regions to fit')
    if len(probes) < 3:
        raise ValueError('need at least 3 probe renders')
    X = np.array([[1.0, t, n] for t, n, _ in probes])
    if np.linalg.matrix_rank(X) < 3:
        raise ValueError('probe settings are collinear; vary Temperature and Tint independently')
    ref = {n: region_lab(reference, regions[n]['ref']) for n in names}
    coef = {}
    for n in names:
        labs = np.array([region_lab(img, regions[n]['other']) for _, _, img in probes])
        coef[n] = (np.linalg.lstsq(X, labs[:, 1], rcond=None)[0], np.linalg.lstsq(X, labs[:, 2], rcond=None)[0])
    M, y = [], []
    for n in names:
        for comp, c in zip((1, 2), coef[n]):
            M.append([c[1], c[2]]); y.append(ref[n][comp] - c[0])
    temperature, tint = np.linalg.lstsq(np.array(M), np.array(y), rcond=None)[0]
    residual = {n: (float(coef[n][0] @ [1, temperature, tint] - ref[n][1]),
                    float(coef[n][1] @ [1, temperature, tint] - ref[n][2])) for n in names}
    slopes = {'da_per_100K': float(np.mean([coef[n][0][1] for n in names]) * 100),
              'da_per_tint': float(np.mean([coef[n][0][2] for n in names])),
              'db_per_100K': float(np.mean([coef[n][1][1] for n in names]) * 100),
              'db_per_tint': float(np.mean([coef[n][1][2] for n in names]))}
    return {'temperature': float(temperature), 'tint': float(tint), 'residual': residual, 'slopes': slopes}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('reference'); ap.add_argument('regions'); ap.add_argument('probes', nargs='+')
    ap.add_argument('--use', nargs='*', help='region names to use (default: all)')
    a = ap.parse_args()
    with open(a.regions) as f:
        regions = json.load(f)
    try:
        probes = [(parse_setting(os.path.basename(p), 'Temperature'), parse_setting(os.path.basename(p), 'Tint'), load_rgb(p))
                  for p in a.probes]
        r = fit(load_rgb(a.reference), regions, probes, a.use)
    except ValueError as e:
        sys.exit(str(e))
    s = r['slopes']
    print(f"response: a* {s['da_per_100K']:+.2f} per 100 K, {s['da_per_tint']:+.3f} per Tint step; "
          f"b* {s['db_per_100K']:+.2f} per 100 K, {s['db_per_tint']:+.3f} per Tint step")
    print(f"best match: Temperature {r['temperature']:.0f}  Tint {r['tint']:+.1f}")
    for n, (da, db) in r['residual'].items():
        print(f'  {n:12s} predicted remaining  da {da:+.1f}  db {db:+.1f}')


if __name__ == '__main__':
    main()
