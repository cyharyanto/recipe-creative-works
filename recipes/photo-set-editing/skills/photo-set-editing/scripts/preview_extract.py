#!/usr/bin/env python3
"""Extract the camera's embedded preview from each RAW file, upright, for fast culling.

usage: preview_extract.py RAW_DIR OUT_DIR [--size 1600]

Uses rawpy (LibRaw) to read the JPEG preview the camera stored in the RAW file, turns it upright,
and saves OUT_DIR/<stem>.jpg. Much faster than developing the RAW, and close to what the camera
showed. Reads RAW files only. Refuses to write into RAW_DIR or into an OUT_DIR that already holds
files, and refuses two RAW files with the same name stem (for example from two cards). Exits
non-zero if any preview could not be extracted.
"""
import os, sys, argparse, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling helpers, also under python -I
from PIL import Image, ImageOps
from common import RAW_EXT

EXIF_ORIENTATION = 0x0112


def upright(im, flip):
    """Turn an embedded preview upright. If the preview carries its own orientation tag, that tag is
    applied; otherwise LibRaw's flip value is used (3 = 180 degrees, 5 = 90 CCW, 6 = 90 CW).
    A preview that is already portrait for a 90-degree flip is assumed to be stored upright."""
    if im.getexif().get(EXIF_ORIENTATION, 1) != 1:
        return ImageOps.exif_transpose(im)
    if flip == 3:
        return im.rotate(180)
    if flip in (5, 6) and im.width > im.height:
        return im.rotate(90 if flip == 5 else -90, expand=True)
    return im


def extract(path, size):
    import rawpy                                   # imported here so the module loads without rawpy
    with rawpy.imread(path) as r:
        t = r.extract_thumb()
        flip = r.sizes.flip
    im = Image.open(io.BytesIO(t.data)) if t.format == rawpy.ThumbFormat.JPEG else Image.fromarray(t.data)
    im = upright(im, flip)
    im.thumbnail((size, size))
    return im.convert('RGB')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raw_dir'); ap.add_argument('out_dir'); ap.add_argument('--size', type=int, default=1600)
    a = ap.parse_args()
    if os.path.abspath(a.out_dir) == os.path.abspath(a.raw_dir):
        sys.exit('refusing to write previews into the RAW folder')
    if os.path.isdir(a.out_dir) and os.listdir(a.out_dir):
        sys.exit(f'refusing: {a.out_dir} already holds files; use a new folder')
    raws = sorted(n for n in os.listdir(a.raw_dir) if n.lower().endswith(RAW_EXT))
    stems = [os.path.splitext(n)[0] for n in raws]
    dupes = sorted({s for s in stems if stems.count(s) > 1})
    if dupes:
        sys.exit(f'refusing: several RAW files share a name stem ({", ".join(dupes)}); previews would overwrite each other')
    os.makedirs(a.out_dir, exist_ok=True)
    made, failed = 0, 0
    for name in raws:
        try:
            im = extract(os.path.join(a.raw_dir, name), a.size)
        except Exception as e:
            print(f'{name}: ERROR {e}'); failed += 1; continue
        im.save(os.path.join(a.out_dir, os.path.splitext(name)[0] + '.jpg'), quality=88)
        made += 1
    print(f'{made} previews -> {a.out_dir}' + (f'; {failed} FAILED' if failed else ''))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
