#!/usr/bin/env python3
"""Lay out the frames of each moment side by side at equal height, for matching by eye.

usage: scene_strips.py RENDER_DIR OUT_DIR SCENES_JSON
SCENES_JSON: {"scene name": ["substring of file name", ...], ...}
  for example {"recessional": ["0357", "0358", "0359"], "portraits": ["0372", "8774"]}
Writes OUT_DIR/<scene>.jpg. Compare faces and whites within a strip, then strips with each other.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

src, out, scenes_path = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
try:
    font = ImageFont.truetype('DejaVuSans-Bold.ttf', 20)
except OSError:
    font = ImageFont.load_default()
names = sorted(n for n in os.listdir(src) if n.lower().endswith(('.jpg', '.jpeg', '.png')))
for scene, keys in json.load(open(scenes_path)).items():
    picked = [n for k in keys for n in names if k in n][:8]
    if not picked:
        print(f'{scene}: no files matched'); continue
    H = 620
    ims = [(n, Image.open(os.path.join(src, n)).convert('RGB')) for n in picked]
    ims = [(n, im.resize((int(im.width * H / im.height), H))) for n, im in ims]
    W = sum(im.width for _, im in ims) + 10 * (len(ims) - 1)
    sheet = Image.new('RGB', (W, H + 30), (30, 30, 30)); d = ImageDraw.Draw(sheet); x = 0
    for n, im in ims:
        sheet.paste(im, (x, 30)); d.text((x + 6, 4), os.path.splitext(n)[0], fill='white', font=font); x += im.width + 10
    if W > 2400:
        sheet = sheet.resize((2400, int(sheet.height * 2400 / W)))
    safe = ''.join(c if c.isalnum() or c in '-_' else '_' for c in scene)
    sheet.save(os.path.join(out, f'{safe}.jpg'), quality=88)
    print(f'{scene}: {len(picked)} frames')
