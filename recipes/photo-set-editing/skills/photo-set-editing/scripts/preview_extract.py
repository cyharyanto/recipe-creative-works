#!/usr/bin/env python3
"""Extract the camera's embedded preview from each RAW file, upright, for fast culling.

usage: preview_extract.py RAW_DIR OUT_DIR [--size 1600]

Uses rawpy (LibRaw) to read the JPEG preview the camera stored in the RAW file, applies the
EXIF orientation, and saves OUT_DIR/<stem>.jpg. Much faster than developing the RAW, and close to
what the camera showed. Reads RAW files only; refuses to write into RAW_DIR.
"""
import argparse, io, os, sys
import rawpy
from PIL import Image, ImageOps

RAW_EXT = ('.dng', '.cr2', '.cr3', '.nef', '.arw', '.raf', '.rw2', '.orf', '.pef', '.srw')


def extract(path, size):
    with rawpy.imread(path) as r:
        t = r.extract_thumb()
        flip = r.sizes.flip
    im = Image.open(io.BytesIO(t.data)) if t.format == rawpy.ThumbFormat.JPEG else Image.fromarray(t.data)
    im = ImageOps.exif_transpose(im)               # previews that carry their own orientation tag
    if flip in (5, 6) and im.width > im.height:    # LibRaw flip 5 = 90 deg CCW, 6 = 90 deg CW
        im = im.rotate(90 if flip == 5 else -90, expand=True)
    im.thumbnail((size, size))
    return im.convert('RGB')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raw_dir'); ap.add_argument('out_dir'); ap.add_argument('--size', type=int, default=1600)
    a = ap.parse_args()
    if os.path.abspath(a.out_dir) == os.path.abspath(a.raw_dir):
        sys.exit('refusing to write previews into the RAW folder')
    os.makedirs(a.out_dir, exist_ok=True)
    n = 0
    for name in sorted(os.listdir(a.raw_dir)):
        if not name.lower().endswith(RAW_EXT):
            continue
        try:
            im = extract(os.path.join(a.raw_dir, name), a.size)
        except Exception as e:
            print(f'{name}: ERROR {e}'); continue
        im.save(os.path.join(a.out_dir, os.path.splitext(name)[0] + '.jpg'), quality=88)
        n += 1
    print(f'{n} previews -> {a.out_dir}')


if __name__ == '__main__':
    main()
