"""Shared helpers for the scripts in this folder: file types, id matching, fonts, colour and regions.
Keep this file next to the scripts that import it.

Regions are boxes in fractions of the image: [left, top, right, bottom], 0 <= left < right <= 1 and
0 <= top < bottom <= 1.
"""
import numpy as np
from PIL import Image, ImageFont

RAW_EXT = ('.dng', '.cr2', '.cr3', '.nef', '.arw', '.raf', '.rw2', '.orf', '.pef', '.srw', '.3fr', '.iiq', '.x3f')
RENDER_EXT = ('.jpg', '.jpeg', '.png', '.tif', '.tiff')


def match_id(stem, key):
    """True when a file name without extension is the id, or ends with it after a non-alphanumeric
    character: "0357" matches "29 - DSC_0357" but not "DSC_10357"."""
    if not key:
        return False
    if stem == key:
        return True
    return stem.endswith(key) and len(stem) > len(key) and not stem[-len(key) - 1].isalnum()


def load_font(size):
    try:
        return ImageFont.truetype('DejaVuSans-Bold.ttf', size)
    except OSError:
        return ImageFont.load_default()


def srgb_to_lab(rgb):
    """sRGB in 0..1 (any shape ending in 3) to CIELAB (D65)."""
    rgb = np.asarray(rgb, np.float32)
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]], np.float32)
    xyz = lin @ m.T / np.array([0.95047, 1.0, 1.08883], np.float32)
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def load_rgb(path, max_side=None):
    """Load an image as float RGB 0..1, optionally downsized so the long side is at most max_side."""
    with Image.open(path) as im:
        im = im.convert('RGB')
        if max_side:
            im.thumbnail((max_side, max_side))
        return np.asarray(im).astype(np.float32) / 255


def check_box(box):
    l, t, r, b = box
    if not (0 <= l < r <= 1 and 0 <= t < b <= 1):
        raise ValueError(f'invalid region {box}: need 0 <= left < right <= 1 and 0 <= top < bottom <= 1')


def region_lab(rgb, box):
    """Median CIELAB of a region given as [left, top, right, bottom] fractions."""
    check_box(box)
    h, w = rgb.shape[:2]
    l, t, r, b = box
    x0, y0, x1, y1 = int(l * w), int(t * h), max(int(r * w), int(l * w) + 1), max(int(b * h), int(t * h) + 1)
    return np.median(srgb_to_lab(rgb[y0:y1, x0:x1]).reshape(-1, 3), 0)


def delta_e(lab1, lab2):
    """CIE76 colour difference."""
    return float(np.linalg.norm(np.asarray(lab1) - np.asarray(lab2)))
