#!/usr/bin/env python3
"""Lay out the frames of each moment side by side at equal height, for matching by eye.

usage: scene_strips.py RENDER_DIR OUT_DIR SCENES_JSON
SCENES_JSON: {"scene name": ["id", ...], ...}, where each id matches a file whose name without
extension equals the id or ends with it after a non-alphanumeric character (for example "0357"
matches "29 - DSC_0357" but not "DSC_10357").
Writes OUT_DIR/<scene>.jpg (up to 8 frames each). Compare faces and whites within a strip, then
strips with each other.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

RENDER_EXT = ('.jpg', '.jpeg', '.png', '.tif', '.tiff')
src, out, scenes_path = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
try:
    font = ImageFont.truetype('DejaVuSans-Bold.ttf', 20)
except OSError:
    font = ImageFont.load_default()
names = sorted(n for n in os.listdir(src) if n.lower().endswith(RENDER_EXT))
with open(scenes_path) as f:
    scenes = json.load(f)
def matches(stem, key):
    if stem == key:
        return True
    return stem.endswith(key) and not stem[-len(key) - 1].isalnum()


used = {}
for scene, keys in scenes.items():
    picked = []
    for k in keys:
        for n in names:
            stem = os.path.splitext(n)[0]
            if matches(stem, k) and n not in picked:
                picked.append(n)
    if len(picked) > 8:
        print(f'{scene}: {len(picked)} frames matched; showing the first 8')
    picked = picked[:8]
    if not picked:
        print(f'{scene}: no files matched'); continue
    safe = ''.join(c if c.isalnum() or c in '-_' else '_' for c in scene)
    if safe in used:
        sys.exit(f'scene names "{used[safe]}" and "{scene}" would write the same file {safe}.jpg')
    used[safe] = scene
    H = 620
    ims = []
    for n in picked:
        with Image.open(os.path.join(src, n)) as im:
            im = im.convert('RGB')
            ims.append((n, im.resize((int(im.width * H / im.height), H))))
    W = sum(im.width for _, im in ims) + 10 * (len(ims) - 1)
    sheet = Image.new('RGB', (W, H + 30), (30, 30, 30)); d = ImageDraw.Draw(sheet); x = 0
    for n, im in ims:
        sheet.paste(im, (x, 30)); d.text((x + 6, 4), os.path.splitext(n)[0], fill='white', font=font); x += im.width + 10
    if W > 2400:
        sheet = sheet.resize((2400, int(sheet.height * 2400 / W)))
    sheet.save(os.path.join(out, f'{safe}.jpg'), quality=88)
    print(f'{scene}: {len(picked)} frames')
