import json
import pytest
import make_jobs
import variant_jobs
from conftest import run

# Crop results from a real run, checked by rendering in Camera Raw (exact 3:2 and 4:5 output,
# crops visually correct). (sensor w, h, orientation, aspect, [cx, cy, scale]) -> L, T, R, B
KNOWN = [
    ((6016, 4000, 1, '3:2', [0.575, 0.5, 0.86]), (0.14229, 0.07, 1.0, 0.93)),
    ((6016, 4000, 6, '4:5', [0.6, 0.5, 0.86]), (0.14262, 0.0, 0.85738, 0.86)),
    ((6016, 4000, 8, '4:5', [0.45, 0.5, 0.85]), (0.14678, 0.025, 0.85322, 0.875)),
    ((5184, 3888, 8, '4:5', [0.5, 0.47, 1.0]), (0.06125, 0.0, 0.99875, 1.0)),
    ((5184, 3888, 1, '3:2', [0.5, 0.5, 0.92]), (0.04, 0.09111, 0.96, 0.90889)),
]


@pytest.mark.parametrize('args,expected', KNOWN)
def test_crop_matches_verified_renders(args, expected):
    w, h, o, aspect, (cx, cy, sc) = args
    box = make_jobs.crop_box(w, h, o, aspect, cx, cy, sc)
    got = tuple(box[k] for k in ('CropLeft', 'CropTop', 'CropRight', 'CropBottom'))
    assert got == pytest.approx(expected, abs=1e-5)
    assert box['CropConstrainToWarp'] == 1


@pytest.mark.parametrize('orientation', [1, 6, 8])
@pytest.mark.parametrize('aspect', ['3:2', '4:5', '1:1'])
def test_crop_has_requested_aspect_in_upright_pixels(orientation, aspect):
    w, h = 6016, 4000
    b = make_jobs.crop_box(w, h, orientation, aspect, 0.4, 0.6, 0.7)
    sw, sh = (b['CropRight'] - b['CropLeft']) * w, (b['CropBottom'] - b['CropTop']) * h
    uw, uh = (sh, sw) if orientation in (6, 8) else (sw, sh)
    want = {'3:2': 1.5, '4:5': 0.8, '1:1': 1.0}[aspect]
    if orientation in (6, 8) and aspect == '3:2':
        want = 2 / 3
    assert uw / uh == pytest.approx(want, rel=1e-3)
    assert 0 <= b['CropLeft'] < b['CropRight'] <= 1 and 0 <= b['CropTop'] < b['CropBottom'] <= 1


@pytest.mark.parametrize('orientation', [2, 4, 5, 7])
def test_mirrored_orientations_refused(orientation):
    with pytest.raises(ValueError):
        make_jobs.crop_box(6016, 4000, orientation, '3:2', 0.5, 0.5, 1.0)


def project(tmp_path, **over):
    p = {
        'source_dir': 'D:/Shoot/Originals', 'work_dir': 'D:/Shoot/_work', 'output_dir': 'D:/Shoot/Edited v1',
        'look': {'Exposure2012': 0.1},
        'devices': {'Cam': {'sensor_px': [6016, 4000], 'settings': {'Temperature': 3300}}},
        'photos': [{'file': 'A_0001.DNG', 'device': 'Cam', 'orientation': 1, 'aspect': '3:2'},
                   {'file': 'A_0002.DNG', 'device': 'Cam', 'orientation': 8, 'aspect': '4:5',
                    'settings': {'Temperature': 3400}}],
    }
    p.update(over)
    path = tmp_path / 'project.json'
    path.write_text(json.dumps(p))
    return path


def test_build_settings_precedence_and_names(tmp_path):
    p = json.loads(project(tmp_path).read_text())
    jobs = make_jobs.build(p)
    assert [j['name'] for j in jobs] == ['01 - A_0001', '02 - A_0002']
    assert jobs[0]['raw'] == 'D:/Shoot/_work/A_0001.DNG'
    assert jobs[0]['props']['Temperature'] == 3300 and jobs[1]['props']['Temperature'] == 3400
    assert jobs[0]['props']['Exposure2012'] == 0.1


@pytest.mark.parametrize('over,message', [
    ({'work_dir': 'D:/Shoot/Originals'}, 'overlap'),
    ({'work_dir': 'd:\\shoot\\originals\\copies'}, 'overlap'),
    ({'output_dir': 'D:/Shoot/_work/out'}, 'new folder outside'),
    ({'output_dir': 'D:/Shoot/Originals/out'}, 'new folder outside'),
    ({'source_dir': ''}, 'needs both'),
])
def test_folder_guards(tmp_path, over, message):
    code, out = run('make_jobs.py', project(tmp_path, **over), tmp_path / 'jobs.jsx')
    assert code != 0 and message in out
    assert not (tmp_path / 'jobs.jsx').exists()


def test_only_guards(tmp_path):
    proj = project(tmp_path)
    code, out = run('make_jobs.py', proj, tmp_path / 'j.jsx', '--only')
    assert code != 0 and 'without file names' in out
    code, out = run('make_jobs.py', proj, tmp_path / 'j.jsx', '--only', 'TYPO')
    assert code != 0 and 'not in the project' in out
    code, out = run('make_jobs.py', proj, tmp_path / 'j.jsx', '--only', 'A_0002')
    assert code == 0 and '1 jobs' in out
    text = (tmp_path / 'j.jsx').read_text()
    assert text.startswith('var SOURCE_DIR = "D:/Shoot/Originals";')


def test_non_raw_and_untested_orientation_refused(tmp_path):
    p = json.loads(project(tmp_path).read_text())
    p['photos'][0]['file'] = 'phone.jpg'
    with pytest.raises(SystemExit):
        make_jobs.build(p)
    p = json.loads(project(tmp_path).read_text())
    p['photos'][0]['orientation'] = 3
    with pytest.raises(SystemExit):
        make_jobs.build(p)
    p['allow_orientation_3'] = True
    assert len(make_jobs.build(p)) == 2


def test_variants_are_a_cartesian_product_with_labelled_names(tmp_path):
    p = json.loads(project(tmp_path).read_text())
    base = make_jobs.build(p, {'A_0001'})[0]
    jobs = variant_jobs.variants(base, {'Temperature': [2950, 3150], 'Tint': [-5, 10]})
    assert len(jobs) == 4
    assert jobs[0]['name'] == '01 - A_0001 [Temperature=2950 Tint=-5]'
    assert {(j['props']['Temperature'], j['props']['Tint']) for j in jobs} == {(2950, -5), (2950, 10), (3150, -5), (3150, 10)}
    assert all(j['props']['CropConstrainToWarp'] == 1 for j in jobs)


def test_variant_jobs_keeps_folder_guards(tmp_path):
    code, out = run('variant_jobs.py', project(tmp_path), tmp_path / 'v.jsx', '--photo', 'A_0001',
                    '--vary', 'Tint=1', '--output-dir', 'D:/Shoot/_work/probe')
    assert code != 0 and 'new folder outside' in out
