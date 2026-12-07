#!/usr/bin/env python3
"""Remove device serial numbers, owner name and GPS from JPEG EXIF, in place, without re-encoding.

usage: strip_identifying_exif.py FILE.jpg [...]

Keeps capture date, camera model, exposure data and the colour profile. Verifies for every file
that the decoded pixels are identical before and after; aborts on the first mismatch.
Run it only on deliverables (copies), never on originals.
"""
import hashlib, sys
import piexif
from PIL import Image

DROP = [piexif.ExifIFD.BodySerialNumber, piexif.ExifIFD.LensSerialNumber, piexif.ExifIFD.CameraOwnerName]


def pixels(path):
    return hashlib.sha256(Image.open(path).tobytes()).hexdigest()


for path in sys.argv[1:]:
    before = pixels(path)
    ex = piexif.load(path)
    for tag in DROP:
        ex['Exif'].pop(tag, None)
    ex['GPS'] = {}
    ex.pop('thumbnail', None); ex['1st'] = {}
    piexif.insert(piexif.dump(ex), path)
    if pixels(path) != before:
        sys.exit(f'ABORT: pixel data changed in {path}')
print(f'stripped {len(sys.argv) - 1} file(s); pixel data verified unchanged')
