#!/usr/bin/env python3
"""Render one photo several ways to compare settings: a test-kitchen probe.

usage: variant_jobs.py PROJECT_JSON OUT_JSX --photo NAME --vary KEY=V1,V2[,...] [--vary ...] --output-dir PATH

Builds the photo's normal job (see make_jobs.py, including its safety checks), then one variant
per combination of the --vary values, named "<job name> [KEY=V ...]". Examples:
  white-balance probe (feed the renders to fit_wb.py):
    --vary Temperature=2950,3150 --vary Tint=-5,10
  perspective correction, off vs auto vs vertical (compare with scene_strips.py using exact names):
    --vary PerspectiveUpright=0,1,3
Use a new output folder: variants are previews for decisions, not deliverables.
"""
import os, argparse, itertools, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling helpers, also under python -I
import make_jobs


def parse_value(v):
    for cast in (int, float):
        try:
            return cast(v)
        except ValueError:
            pass
    return v


def variants(job, vary):
    keys = list(vary)
    out = []
    for combo in itertools.product(*(vary[k] for k in keys)):
        props = dict(job['props'])
        props.update(dict(zip(keys, combo)))
        label = ' '.join(f'{k}={v}' for k, v in zip(keys, combo))
        out.append({'raw': job['raw'], 'name': f"{job['name']} [{label}]", 'props': props})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project'); ap.add_argument('out_jsx')
    ap.add_argument('--photo', required=True)
    ap.add_argument('--vary', action='append', required=True, metavar='KEY=V1,V2')
    ap.add_argument('--output-dir', required=True)
    a = ap.parse_args()
    vary = {}
    for spec in a.vary:
        key, _, values = spec.partition('=')
        if not key or not values:
            sys.exit(f'bad --vary {spec!r}; expected KEY=V1,V2')
        vary[key] = [parse_value(v) for v in values.split(',')]
    with open(a.project) as f:
        project = json.load(f)
    make_jobs.check_folders(project, a.output_dir)
    base = make_jobs.build(project, {a.photo})
    jobs = variants(base[0], vary)
    with open(a.out_jsx, 'w') as f:
        f.write('var SOURCE_DIR = ' + json.dumps(project['source_dir']) + ';\n')
        f.write('var OUTDIR = ' + json.dumps(a.output_dir) + ';\n')
        f.write('var JOBS = ' + json.dumps(jobs, indent=0) + ';\n')
    print(f'{len(jobs)} variants of {a.photo} -> {a.out_jsx}')


if __name__ == '__main__':
    main()
