#!/usr/bin/env python3
"""Remove identifying EXIF from JPEG deliverables without re-encoding the image.

usage: strip_identifying_exif.py FILE.jpg [...]

Removes: body and lens serial numbers, owner name, artist, copyright, host computer, image unique
ID, the MakerNote (where many cameras store serial numbers), all GPS data and the embedded
thumbnail. Keeps capture date, camera model, exposure data and the colour profile.
For each file: writes to a temporary file, re-reads it to confirm the tags are gone and that the
decoded pixels are identical, and only then replaces the original deliverable. On any failure the
deliverable is left exactly as it was. XMP and IPTC blocks are not touched by this script; remove
identifying XMP when exporting (photoshop/batch.jsx does) or check it separately.
Run it only on deliverables (copies), never on originals.
"""
import hashlib, os, shutil, sys, tempfile
import piexif
from PIL import Image

DROP = {
    '0th': [piexif.ImageIFD.Artist, piexif.ImageIFD.Copyright, piexif.ImageIFD.HostComputer],
    'Exif': [piexif.ExifIFD.BodySerialNumber, piexif.ExifIFD.LensSerialNumber, piexif.ExifIFD.CameraOwnerName,
             piexif.ExifIFD.ImageUniqueID, piexif.ExifIFD.MakerNote],
}


def pixels(path):
    with Image.open(path) as im:
        return hashlib.sha256(im.tobytes()).hexdigest()


def leftovers(path):
    ex = piexif.load(path)
    found = [f'{ifd}:{t}' for ifd, tags in DROP.items() for t in tags if t in ex.get(ifd, {})]
    if ex.get('GPS'):
        found.append('GPS')
    if ex.get('thumbnail'):
        found.append('thumbnail')
    return found


def strip(path):
    before = pixels(path)
    ex = piexif.load(path)
    for ifd, tags in DROP.items():
        for t in tags:
            ex.get(ifd, {}).pop(t, None)
    ex['GPS'] = {}
    ex['thumbnail'] = None
    ex['1st'] = {}
    fd, tmp = tempfile.mkstemp(suffix='.jpg', dir=os.path.dirname(os.path.abspath(path)))
    os.close(fd)
    try:
        shutil.copyfile(path, tmp)
        piexif.insert(piexif.dump(ex), tmp)
        if pixels(tmp) != before:
            raise RuntimeError('pixel data would change')
        left = leftovers(tmp)
        if left:
            raise RuntimeError('tags still present: ' + ', '.join(left))
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def main():
    for p in sys.argv[1:]:
        try:
            strip(p)
        except Exception as e:
            sys.exit(f'ABORT on {p}: {e} (file left unchanged)')
    print(f'stripped {len(sys.argv) - 1} file(s); tags verified gone and pixel data verified unchanged')


if __name__ == '__main__':
    main()
