"""Cut the retro toolbar/status icons out of the approved Grok mockup
(art/brand_v1/grok_raw/retro_v1/retro.png). This script only crops, keys the flat
button-face grey (#D8D8D8) to transparent, scales and makes greyed "disabled"
copies (desaturate + lighten). It draws nothing.
Run:  python3 -I cut_icons.py <netfarer-pub_v1 dir> <out images dir>"""
import os, sys
from PIL import Image

PUB, OUT = sys.argv[1], sys.argv[2]
SRC = os.path.join(PUB, "art/brand_v1/grok_raw/retro_v1/retro.png")
im = Image.open(SRC).convert("RGB")
FACE = (216, 216, 216)

# (name, x0, y0, x1, y1): search boxes inside each mockup button (icon part only)
BOXES = [
    ("back", 20, 96, 118, 150), ("forward", 139, 96, 238, 150),
    ("reload", 259, 96, 359, 150), ("home", 380, 96, 483, 150),
    ("search", 504, 96, 609, 150), ("print", 650, 99, 710, 148),
    ("security", 776, 97, 828, 149), ("stop", 892, 98, 952, 149),
    ("folder", 26, 204, 70, 240),          # Bookmarks button folder
    ("lock_url", 347, 205, 382, 242),      # padlock in the Location field
    ("lock_status", 20, 648, 80, 708),     # status bar padlock
]


def dist(p, q):
    return max(abs(a - b) for a, b in zip(p, q))


def bbox(box, bg):
    x0, y0, x1, y1 = box
    xs, ys = [], []
    for y in range(y0, y1):
        for x in range(x0, x1):
            if dist(im.getpixel((x, y)), bg) > 28:
                xs.append(x); ys.append(y)
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def keyed(crop, bg):
    """Face grey -> transparent; edge pixels blended with the face get partial alpha
    then are hardened (style guide: hard alpha at 16/32)."""
    c = crop.convert("RGBA")
    px = c.load()
    for y in range(c.height):
        for x in range(c.width):
            r, g, b, a = px[x, y]
            if dist((r, g, b), bg) <= 18:
                px[x, y] = (0, 0, 0, 0)
    return c


def fit(img, size):
    """Scale into a size x size square, keep aspect, centre, hard alpha."""
    w, h = img.size
    s = size / max(w, h)
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    # premultiply-safe downscale: scale RGBA, then threshold alpha
    sm = img.resize((nw, nh), Image.LANCZOS)
    px = sm.load()
    for y in range(nh):
        for x in range(nw):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255 if a >= 110 else 0)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(sm, ((size - nw) // 2, (size - nh) // 2))
    return out


def disabled(img):
    """Greyed copy for disabled buttons: luminance, pulled towards the face grey."""
    d = img.copy()
    px = d.load()
    for y in range(d.height):
        for x in range(d.width):
            r, g, b, a = px[x, y]
            if a:
                l = int(0.3 * r + 0.59 * g + 0.11 * b)
                l = int(128 + (l - 128) * 0.45) + 18   # low contrast, light
                px[x, y] = (l, l, l, a)
    return d


os.makedirs(OUT, exist_ok=True)
SIZES = {"lock_url": [16], "lock_status": [16, 24], "folder": [16, 20]}
for name, *box in BOXES:
    bb = bbox(box, FACE if name != "lock_url" else (253, 253, 253))
    pad = 1
    crop = im.crop((bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad))
    k = keyed(crop, FACE if name != "lock_url" else (253, 253, 253))
    for size in SIZES.get(name, [32]):
        f = fit(k, size)
        f.save(os.path.join(OUT, f"{name}_{size}.png"), optimize=True)
        if name in ("back", "forward", "reload", "home", "search", "print", "security", "stop"):
            disabled(f).save(os.path.join(OUT, f"{name}_{size}_off.png"), optimize=True)
    print(name, bb, crop.size)

# ---- Grok lock sheet (art/grok_raw/locks_v1/sheet.png): unlocked + broken padlock ----
LOCKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art/grok_raw/locks_v1/sheet.png")
if os.path.exists(LOCKS):
    sh = Image.open(LOCKS).convert("RGB")
    MAG = (255, 0, 255)
    for name, half in (("lock_open", (0, 0, 640, 720)), ("lock_broken", (640, 0, 1280, 720))):
        part = sh.crop(half)
        px = part.load()
        xs, ys = [], []
        for y in range(part.height):
            for x in range(part.width):
                r, g, b = px[x, y]
                if not (r > 170 and b > 170 and g < 110):       # not magenta-ish
                    xs.append(x); ys.append(y)
        part = part.crop((min(xs), min(ys), max(xs) + 1, max(ys) + 1)).convert("RGBA")
        px = part.load()
        for y in range(part.height):
            for x in range(part.width):
                r, g, b, a = px[x, y]
                if r > 170 and b > 170 and g < 110:
                    px[x, y] = (0, 0, 0, 0)
        for size in (16, 24):
            fit(part, size).save(os.path.join(OUT, f"{name}_{size}.png"), optimize=True)
        print(name, part.size)
