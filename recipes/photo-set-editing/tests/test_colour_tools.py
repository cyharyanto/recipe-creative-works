import json
import numpy as np
import pytest
from PIL import Image
import common
import fit_wb
from conftest import run


def lab_to_srgb(lab):
    """Inverse of common.srgb_to_lab, for building synthetic test images."""
    L, a, b = lab
    fy = (L + 16) / 116; fx = fy + a / 500; fz = fy - b / 200
    f = np.array([fx, fy, fz])
    xyz = np.where(f ** 3 > 0.008856, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.95047, 1.0, 1.08883])
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    lin = np.linalg.solve(m, xyz)
    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.clip(lin, 0, None), 1 / 2.4) - 0.055)
    return np.clip(srgb, 0, 1)


def test_lab_of_reference_colours():
    assert common.srgb_to_lab([1, 1, 1]) == pytest.approx([100, 0, 0], abs=0.1)
    assert common.srgb_to_lab([0, 0, 0]) == pytest.approx([0, 0, 0], abs=0.1)
    assert common.delta_e([50, 0, 0], [50, 3, 4]) == pytest.approx(5.0)


def two_patch_image(lab_left, lab_right, size=(80, 40)):
    img = np.zeros((size[1], size[0], 3), np.float32)
    img[:, : size[0] // 2] = lab_to_srgb(lab_left)
    img[:, size[0] // 2:] = lab_to_srgb(lab_right)
    return img


REGIONS = {'left': {'ref': [0.05, 0.1, 0.45, 0.9], 'other': [0.05, 0.1, 0.45, 0.9]},
           'right': {'ref': [0.55, 0.1, 0.95, 0.9], 'other': [0.55, 0.1, 0.95, 0.9]}}


def test_fit_wb_recovers_a_known_linear_response():
    # Synthetic device: a* = a0 + 1.0 per 100 K + 0.2 per tint; b* = b0 + 3.0 per 100 K - 0.5 per tint.
    def device(temp, tint, base):
        return [base[0], base[1] + (temp - 3000) / 100 * 1.0 + tint * 0.2, base[2] + (temp - 3000) / 100 * 3.0 - tint * 0.5]
    left, right = (85, 1, 6), (60, 15, 20)
    true_temp, true_tint = 3120.0, -4.0
    reference = two_patch_image(device(true_temp, true_tint, left), device(true_temp, true_tint, right))
    probes = [(t, n, two_patch_image(device(t, n, left), device(t, n, right)))
              for t, n in [(2950, -5), (3150, -5), (2950, 10), (3150, 10)]]
    r = fit_wb.fit(reference, REGIONS, probes)
    assert r['temperature'] == pytest.approx(true_temp, abs=8)
    assert r['tint'] == pytest.approx(true_tint, abs=0.4)
    assert r['slopes']['db_per_tint'] == pytest.approx(-0.5, abs=0.05)


def test_fit_wb_refuses_too_few_or_collinear_probes():
    img = two_patch_image((80, 0, 5), (60, 10, 10))
    with pytest.raises(ValueError):
        fit_wb.fit(img, REGIONS, [(2950, 0, img), (3150, 0, img)])
    with pytest.raises(ValueError):
        fit_wb.fit(img, REGIONS, [(2950, 0, img), (3050, 0, img), (3150, 0, img)])


def test_compare_regions_reports_zero_for_identical_images(tmp_path):
    img = (two_patch_image((80, 0, 5), (60, 10, 10)) * 255).round().astype(np.uint8)
    Image.fromarray(img).save(tmp_path / 'a.png'); Image.fromarray(img).save(tmp_path / 'b.png')
    (tmp_path / 'r.json').write_text(json.dumps(REGIONS))
    code, out = run('compare_regions.py', tmp_path / 'a.png', tmp_path / 'b.png', tmp_path / 'r.json')
    assert code == 0 and out.count('dE  0.0') == 2
