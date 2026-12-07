import io
import piexif
import pytest
from PIL import Image
import strip_identifying_exif as strip_mod
from conftest import run


def test_fingerprint_covers_subfolders_and_detects_every_change(tmp_path):
    src = tmp_path / 'src'
    (src / 'card1').mkdir(parents=True); (src / 'card2').mkdir()
    (src / 'card1' / 'a.raw').write_bytes(b'a')
    (src / 'card2' / 'b.raw').write_bytes(b'b')
    (src / 'two  spaces.raw').write_bytes(b'c')
    manifest = tmp_path / 'm.sha256'
    assert run('fingerprint.py', 'create', src, manifest)[0] == 0
    assert run('fingerprint.py', 'verify', src, manifest)[0] == 0
    (src / 'card2' / 'b.raw').write_bytes(b'changed')
    (src / 'card1' / 'a.raw').unlink()
    (src / 'card3').mkdir(); (src / 'card3' / 'n.raw').write_bytes(b'n')
    code, out = run('fingerprint.py', 'verify', src, manifest)
    assert code == 1
    assert 'CHANGED: card2/b.raw' in out and 'MISSING: card1/a.raw' in out and 'ADDED: card3/n.raw' in out


def test_fingerprint_refuses_unsafe_manifests(tmp_path):
    src = tmp_path / 'src'; src.mkdir(); (src / 'x').write_bytes(b'x')
    code, out = run('fingerprint.py', 'create', src, src / 'm.sha256')
    assert code != 0 and 'outside the source folder' in out
    m = tmp_path / 'm.sha256'
    run('fingerprint.py', 'create', src, m)
    code, out = run('fingerprint.py', 'create', src, m)
    assert code != 0 and 'refusing to overwrite' in out


def planted_jpeg(path):
    thumb = io.BytesIO(); Image.new('RGB', (16, 12), (1, 2, 3)).save(thumb, 'JPEG')
    ex = {'0th': {piexif.ImageIFD.Model: b'ModelX', piexif.ImageIFD.Artist: b'Jane Doe',
                  piexif.ImageIFD.Copyright: b'(c) Jane', piexif.ImageIFD.HostComputer: b'janes-pc'},
          'Exif': {piexif.ExifIFD.DateTimeOriginal: b'2026:01:01 10:00:00', piexif.ExifIFD.BodySerialNumber: b'SN1',
                   piexif.ExifIFD.LensSerialNumber: b'SN2', piexif.ExifIFD.MakerNote: b'SERIAL=SN1',
                   piexif.ExifIFD.ImageUniqueID: b'abc', piexif.ExifIFD.CameraOwnerName: b'Jane'},
          'GPS': {piexif.GPSIFD.GPSLatitudeRef: b'N'}, '1st': {}, 'thumbnail': thumb.getvalue()}
    Image.new('RGB', (64, 48), (120, 80, 40)).save(path, exif=piexif.dump(ex), quality=90)


def test_strip_removes_identifying_tags_and_keeps_pixels(tmp_path):
    f = tmp_path / 'a.jpg'; planted_jpeg(f)
    before = strip_mod.pixels(f)
    strip_mod.strip(str(f))
    assert strip_mod.pixels(f) == before
    assert strip_mod.leftovers(str(f)) == []
    ex = piexif.load(str(f))
    assert ex['0th'][piexif.ImageIFD.Model] == b'ModelX'
    assert ex['Exif'][piexif.ExifIFD.DateTimeOriginal] == b'2026:01:01 10:00:00'


def test_strip_leaves_file_untouched_when_verification_fails(tmp_path, monkeypatch):
    f = tmp_path / 'a.jpg'; planted_jpeg(f)
    original = f.read_bytes()
    calls = iter(['before', 'after-differs'])
    monkeypatch.setattr(strip_mod, 'pixels', lambda path: next(calls))
    with pytest.raises(RuntimeError):
        strip_mod.strip(str(f))
    assert f.read_bytes() == original
    assert sorted(p.name for p in tmp_path.iterdir()) == ['a.jpg']   # no temporary file left behind


def test_scene_strip_matching_is_exact_and_names_cannot_collide(tmp_path):
    renders = tmp_path / 'r'; renders.mkdir()
    for n in ('01 - DSC_0357', '02 - DSC_10357', '03 - DSC_0358'):
        Image.new('RGB', (60, 40), (90, 90, 90)).save(renders / f'{n}.jpg')
    scenes = tmp_path / 's.json'
    scenes.write_text('{"a b": ["0357", "0357", "0358"], "c": ["10357"]}')
    code, out = run('scene_strips.py', renders, tmp_path / 'out', scenes)
    assert code == 0 and 'a b: 2 frames' in out and 'c: 1 frames' in out
    scenes.write_text('{"a b": ["0357"], "a_b": ["0358"]}')
    code, out = run('scene_strips.py', renders, tmp_path / 'out2', scenes)
    assert code != 0 and 'would write the same file' in out
