#!/usr/bin/env python3
"""Prove that source files are untouched: create a SHA-256 manifest before work, verify it after.

usage:
  fingerprint.py create SOURCE_DIR MANIFEST     # run before any work; keep MANIFEST outside SOURCE_DIR
  fingerprint.py verify SOURCE_DIR MANIFEST     # exit 0 only if every file matches and none was added

Covers every file in SOURCE_DIR and its subfolders (paths stored relative, with "/").
The manifest is sha256sum-compatible ("<hash>  <relative path>").
Reads files only. Never writes inside SOURCE_DIR.
"""
import hashlib, os, sys


def digest(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(chunk), b''):
            h.update(block)
    return h.hexdigest()


def files(src):
    out = []
    for root, _, names in os.walk(src):
        for n in names:
            out.append(os.path.relpath(os.path.join(root, n), src).replace(os.sep, '/'))
    return sorted(out)


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ('create', 'verify'):
        sys.exit(__doc__)
    mode, src, manifest = sys.argv[1:]
    if os.path.realpath(manifest).startswith(os.path.realpath(src) + os.sep):
        sys.exit('refusing: keep the manifest outside the source folder')
    if mode == 'create':
        if os.path.exists(manifest):
            sys.exit(f'refusing to overwrite existing manifest {manifest}')
        names = files(src)
        with open(manifest, 'w') as m:
            for n in names:
                m.write(f'{digest(os.path.join(src, n))}  {n}\n')
        print(f'fingerprinted {len(names)} files -> {manifest}')
        return
    with open(manifest) as m:
        expected = {}
        for line in m:
            if line.strip():
                h, n = line.rstrip('\n').split('  ', 1)
                expected[n] = h
    present = set(files(src))
    changed = [n for n, h in expected.items() if n in present and digest(os.path.join(src, n)) != h]
    missing = sorted(set(expected) - present)
    added = sorted(present - set(expected))
    for label, items in (('CHANGED', changed), ('MISSING', missing), ('ADDED', added)):
        for n in items:
            print(f'{label}: {n}')
    ok = not (changed or missing or added)
    print(f"{'OK' if ok else 'FAIL'}: {len(expected)} in manifest, {len(changed)} changed, "
          f'{len(missing)} missing, {len(added)} added')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
