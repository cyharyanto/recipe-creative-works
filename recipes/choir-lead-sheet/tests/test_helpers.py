import shutil
import pytest
from PIL import Image
import proof_tiles
from conftest import run


def score_image(tmp_path):
    src = tmp_path / 'scores'; src.mkdir()
    image = src / 'score.png'
    Image.new('L', (200, 360), 255).save(image)
    return src, image


def test_tiles_overlap_and_cover_the_whole_image():
    for size, n in ((360, 3), (201, 2), (100, 1)):
        boxes = proof_tiles.tile_boxes(size, n, 0.4)
        assert boxes[0][0] == 0 and boxes[-1][1] == size
        assert all(b[0] < a[1] for a, b in zip(boxes, boxes[1:]))


def test_tiles_are_magnified_and_named_by_row_and_column(tmp_path):
    src, image = score_image(tmp_path)
    out = tmp_path / 'tiles'
    code, text = run('proof_tiles.py', image, out)
    assert code == 0, text
    names = sorted(p.name for p in out.iterdir())
    assert names == ['r01c1.png', 'r01c2.png', 'r02c1.png', 'r02c2.png', 'r03c1.png', 'r03c2.png']
    assert Image.open(out / 'r01c1.png').height > 360 / 3 * 3


def test_tiles_refuse_the_score_folder_a_used_folder_and_a_bad_overlap(tmp_path):
    src, image = score_image(tmp_path)
    code, text = run('proof_tiles.py', image, src / 'tiles')
    assert code != 0 and 'outside the folder' in text
    used = tmp_path / 'used'; used.mkdir(); (used / 'keep.png').write_bytes(b'x')
    code, text = run('proof_tiles.py', image, used)
    assert code != 0 and 'already holds files' in text
    code, text = run('proof_tiles.py', image, tmp_path / 'new', '--overlap', '0.95')
    assert code != 0 and 'overlap' in text
    assert sorted(p.name for p in src.iterdir()) == ['score.png']


def test_engrave_refuses_a_folder_that_holds_an_earlier_version(tmp_path):
    score = tmp_path / 'song.ly'; score.write_text('{ c1 }', encoding='utf-8')
    v1 = tmp_path / 'v1'; v1.mkdir(); (v1 / 'song.pdf').write_bytes(b'earlier')
    code, text = run('engrave.py', score, v1)
    assert code != 0 and 'already holds files' in text
    assert (v1 / 'song.pdf').read_bytes() == b'earlier'


@pytest.mark.skipif(not shutil.which('lilypond'), reason='LilyPond is not installed')
def test_engrave_fails_on_a_lilypond_warning(tmp_path):
    score = tmp_path / 'bad.ly'
    score.write_text('\\version "2.24.0"\n{ \\time 4/4 c\'4 c\'4 c\'4 | c\'1 | }\n', encoding='utf-8')
    code, text = run('engrave.py', score, tmp_path / 'out')
    assert code != 0 and 'barcheck' in text.lower()


@pytest.mark.skipif(not shutil.which('lilypond'), reason='LilyPond is not installed')
def test_the_example_engraves_without_warnings(tmp_path):
    from conftest import SKILL
    import os
    ly = tmp_path / 'example.ly'
    assert run('numbered_to_ly.py', os.path.join(SKILL, 'assets', 'example-transcription.txt'), ly)[0] == 0
    code, text = run('engrave.py', ly, tmp_path / 'v1')
    assert code == 0, text
    assert (tmp_path / 'v1' / 'example.pdf').exists()


def test_fingerprint_detects_a_changed_score_and_keeps_the_manifest_outside(tmp_path):
    src, image = score_image(tmp_path)
    manifest = tmp_path / 'scores.sha256'
    assert run('fingerprint.py', 'create', src, manifest)[0] == 0
    assert run('fingerprint.py', 'verify', src, manifest)[0] == 0
    image.write_bytes(b'changed')
    code, text = run('fingerprint.py', 'verify', src, manifest)
    assert code == 1 and 'CHANGED: score.png' in text
    code, text = run('fingerprint.py', 'create', src, src / 'm.sha256')
    assert code != 0 and 'outside the source folder' in text


def test_tiles_refuse_the_score_folder_reached_through_a_link(tmp_path):
    src, image = score_image(tmp_path)
    link = tmp_path / 'link'; link.symlink_to(src)
    code, text = run('proof_tiles.py', link / 'score.png', src / 'tiles')
    assert code != 0 and 'outside the folder' in text
    assert sorted(p.name for p in src.iterdir()) == ['score.png']
