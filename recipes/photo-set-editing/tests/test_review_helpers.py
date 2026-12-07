import io
import json
from datetime import datetime
import numpy as np
import pytest
from PIL import Image
import common
import contact_sheets
import face_crops
import fit_wb
import measure_whites
import preview_extract
from conftest import run


@pytest.mark.parametrize('stem,key,expected', [
    ('29 - DSC_0357', '0357', True),
    ('DSC_0357', 'DSC_0357', True),
    ('DSC_10357', '0357', False),
    ('IMGP9372', '9372', False),      # a letter before the id is not a boundary: use the full id
    ('38 - IMGP9372', 'IMGP9372', True),
    ('0357', '', False),
])
def test_match_id(stem, key, expected):
    assert common.match_id(stem, key) is expected


@pytest.mark.parametrize('box', [[1.0, 0.2, 1.0, 0.5], [0.5, 0.5, 0.4, 0.6], [-0.1, 0, 0.5, 0.5], [0, 0, 1.2, 1]])
def test_invalid_regions_are_refused(box):
    with pytest.raises(ValueError):
        common.region_lab(np.ones((10, 10, 3), np.float32), box)


def tagged(im, orientation):
    """The image as a JPEG carrying its own EXIF orientation tag."""
    exif = Image.Exif(); exif[0x0112] = orientation
    b = io.BytesIO(); im.save(b, 'JPEG', exif=exif.tobytes()); b.seek(0)
    return Image.open(b)


def marker(w=60, h=40):
    """Landscape image with a bright top-left corner, to see where the corner ends up."""
    a = np.zeros((h, w, 3), np.uint8); a[:8, :8] = 255
    return Image.fromarray(a)


def bright_corner(im):
    a = np.asarray(im.convert('L')); h, w = a.shape
    corners = {'tl': a[:5, :5].mean(), 'tr': a[:5, -5:].mean(), 'bl': a[-5:, :5].mean(), 'br': a[-5:, -5:].mean()}
    return max(corners, key=corners.get)


def test_upright_uses_flip_when_preview_has_no_tag():
    assert bright_corner(preview_extract.upright(marker(), 1)) == 'tl'
    assert bright_corner(preview_extract.upright(marker(), 3)) == 'br'
    cw = preview_extract.upright(marker(), 6)           # 90 degrees clockwise
    assert cw.size == (40, 60) and bright_corner(cw) == 'tr'
    ccw = preview_extract.upright(marker(), 5)          # 90 degrees counter-clockwise
    assert ccw.size == (40, 60) and bright_corner(ccw) == 'bl'


def test_upright_prefers_the_preview_own_tag():
    im = tagged(marker(), 3)
    assert bright_corner(preview_extract.upright(im, 6)) == 'br'   # tag wins; flip value ignored


def test_upright_leaves_portrait_preview_alone_for_90_degree_flips():
    portrait = marker(40, 60)
    assert preview_extract.upright(portrait, 6).size == (40, 60)


def test_preview_extract_refusals(tmp_path):
    raws = tmp_path / 'raw'; raws.mkdir()
    (raws / 'DSC_0001.ARW').write_bytes(b'x'); (raws / 'DSC_0001.DNG').write_bytes(b'x')
    code, out = run('preview_extract.py', raws, tmp_path / 'out')
    assert code != 0 and 'share a name stem' in out
    (raws / 'DSC_0001.DNG').unlink()
    busy = tmp_path / 'busy'; busy.mkdir(); (busy / 'old.jpg').write_bytes(b'x')
    code, out = run('preview_extract.py', raws, busy)
    assert code != 0 and 'already holds files' in out
    code, out = run('preview_extract.py', raws, raws)
    assert code != 0 and 'into the RAW folder' in out


def test_contact_sheet_order_and_hints(tmp_path):
    prev = tmp_path / 'p'; prev.mkdir()
    for n, shade in (('B', 40), ('A', 200), ('C', 41)):
        Image.new('RGB', (80, 60), (shade, shade, shade)).save(prev / f'{n}.jpg')
    project = tmp_path / 'project.json'
    project.write_text(json.dumps({'photos': [{'file': 'A.DNG', 'time': '2026:01:01 10:00:00'},
                                              {'file': 'B.DNG', 'time': '2026:01:01 10:00:05'},
                                              {'file': 'C.DNG', 'time': ''}]}))
    times = contact_sheets.capture_times(str(project))
    assert times['A'] == datetime(2026, 1, 1, 10, 0, 0) and 'C' not in times
    assert contact_sheets.ordered(['C.jpg', 'B.jpg', 'A.jpg'], times) == ['A.jpg', 'B.jpg', 'C.jpg']
    code, out = run('contact_sheets.py', prev, tmp_path / 'out', '--project', project)
    assert code == 0 and '3 frames -> 1 sheets' in out
    rows = (tmp_path / 'out' / 'cull_stats.csv').read_text().splitlines()
    assert rows[1].startswith('0,A,') and rows[2].startswith('1,B,') and ',5.0,' in rows[2]


def test_face_crop_box_stays_inside_the_image():
    assert face_crops.crop_box(1000, 800, 0.5, 0.5, 400) == (300, 200, 700, 600)
    assert face_crops.crop_box(1000, 800, 0.0, 1.0, 400) == (0, 400, 400, 800)
    assert face_crops.crop_box(300, 300, 0.5, 0.5, 400) == (0, 0, 400, 400)


def test_measure_whites_on_a_known_patch(tmp_path):
    a = np.full((200, 300, 3), 60, np.uint8)                 # dark grey scene
    a[:40, :] = (235, 233, 226)                              # a warm white wall across the top
    path = tmp_path / 'x.png'; Image.fromarray(a).save(path)
    wL, wA, wB, clip, medL = measure_whites.whites(str(path))
    expected = common.srgb_to_lab(np.array([235, 233, 226]) / 255)
    assert (wL, wA, wB) == pytest.approx(tuple(expected), abs=0.3)
    assert clip == 0


def test_fit_wb_rejects_unknown_region_names():
    img = np.ones((10, 10, 3), np.float32) * 0.5
    regions = {'white': {'ref': [0, 0, 1, 1], 'other': [0, 0, 1, 1]}}
    probes = [(2950, -5, img), (3150, -5, img), (2950, 10, img)]
    with pytest.raises(ValueError, match='unknown region'):
        fit_wb.fit(img, regions, probes, use=['whtie'])
