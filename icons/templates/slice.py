# Cuts drawn icon sheets into the PNG files Kick the Chuddy 2.0 looks for.
#
#   python icons/templates/slice.py            (needs Pillow:  pip install pillow)
#
# For each sheet-*.png in this folder (or a copy whose name starts the same, e.g.
# "sheet-1-weapons-and-buttons-done.png"; the newest one wins), every box you drew in becomes
# icons/<name>.png with the white background made transparent. Empty boxes are skipped,
# so those icons keep their emoji.
import glob, json, os, sys
from collections import deque
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)   # optional: another output folder
layout = json.load(open(os.path.join(HERE, 'layout.json')))
INSET, WHITE, MIN_INK, PAD = 4, 228, 40, 4


def is_bg(p):
    return p[3] < 24 or (p[0] >= WHITE and p[1] >= WHITE and p[2] >= WHITE)


def cut(img):
    """Make the background transparent: only white that touches the edge of the box, so white
    parts inside a drawing (eyes, teeth, shine) stay white."""
    img = img.convert('RGBA'); w, h = img.size; px = img.load()
    seen = bytearray(w * h); q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    while q:
        x, y = q.popleft(); i = y * w + x
        if seen[i] or not is_bg(px[x, y]):
            continue
        seen[i] = 1; px[x, y] = (255, 255, 255, 0)
        if x > 0: q.append((x - 1, y))
        if x < w - 1: q.append((x + 1, y))
        if y > 0: q.append((x, y - 1))
        if y < h - 1: q.append((x, y + 1))
    ink = sum(1 for i in range(w * h) if not seen[i] and not is_bg(px[i % w, i // w]))
    return img, ink


made, skipped = [], 0
for sheet, info in layout.items():
    files = [f for f in glob.glob(os.path.join(HERE, sheet + '*'))
             if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp'))]
    if not files:
        continue
    src = max(files, key=os.path.getmtime)
    im = Image.open(src).convert('RGBA')
    W, H = info['size']; sx, sy = im.width / W, im.height / H
    for name, x, y, bw, bh in info['cells']:
        box = (round((x + INSET) * sx), round((y + INSET) * sy), round((x + bw - INSET) * sx), round((y + bh - INSET) * sy))
        icon, ink = cut(im.crop(box))
        if ink < MIN_INK:
            skipped += 1; continue
        l, t, r, b = icon.getbbox()
        icon = icon.crop((l, t, r, b)); side = max(icon.width, icon.height) + PAD * 2
        sq = Image.new('RGBA', (side, side), (255, 255, 255, 0))
        sq.paste(icon, ((side - icon.width) // 2, (side - icon.height) // 2))
        sq.save(os.path.join(OUT, name + '.png')); made.append(name)
    print(f'{os.path.basename(src)}: done')
print(f'\n{len(made)} icons saved to {OUT}' + (f' ({skipped} empty boxes kept their emoji)' if skipped else ''))
if made:
    print('  ' + ', '.join(made))
