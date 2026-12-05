"""nf-retro_v2: cut the toolbar/status icons out of the ONE batched Grok sheet
(art/grok_raw/toolbar_v2/sheet.png, 4x3 grid on flat magenta). This script only
crops, keys the magenta out, scales (premultiplied, then hard alpha), and makes
greyed "disabled" copies (desaturate + lighten). It draws nothing.

Also scales the existing 256 px W-globe throbber sheet down to a 96 px sheet
(the retro toolbar is taller now). Scaling only.

Run:  python3 -I cut_icons_v2.py <nf-retro_v2 dir> <netfarer-pub_v1 dir>
"""
import os, sys
from PIL import Image

ROOT, PUB = sys.argv[1], sys.argv[2]
SHEET = os.path.join(ROOT, "art/grok_raw/toolbar_v2/sheet.png")
OUT = os.path.join(ROOT, "profile/chrome/images")
PREV = os.path.join(ROOT, "art/preview_v2")
os.makedirs(OUT, exist_ok=True)
os.makedirs(PREV, exist_ok=True)

sh = Image.open(SHEET).convert("RGB")
W, H = sh.size
COLS, ROWS = 4, 3
CW, CH = W // COLS, H // ROWS

# grid order, left to right, top row first (see prompt.txt); None = empty cell
NAMES = ["back", "forward", "reload", "home",
         "search", "print", "stop", "folder",
         "lock_closed", "lock_open", "lock_broken", None]

# what to export at which pixel sizes
SIZES = {
    "back": [32], "forward": [32], "reload": [32], "home": [32],
    "search": [32], "print": [32], "stop": [32],
    "folder": [16, 24],
    "lock_closed": [16, 24, 32],     # 32 = Security button + status bar, 24 = Location field
    "lock_open": [16, 24, 32],
    "lock_broken": [16, 24, 32],
}
DISABLED = {"back", "forward", "reload", "home", "search", "print", "stop", "lock_closed"}


def is_key(r, g, b):
    """Magenta background, including the JPEG-ish fringe blended with it."""
    return r > 150 and b > 150 and g < 120 and abs(r - b) < 90


def cut(cell):
    c = cell.convert("RGBA")
    px = c.load()
    xs, ys = [], []
    for y in range(c.height):
        for x in range(c.width):
            r, g, b, a = px[x, y]
            if is_key(r, g, b):
                px[x, y] = (0, 0, 0, 0)
            else:
                xs.append(x); ys.append(y)
    # pink fringe: an opaque pixel next to the key that is still clearly magenta-tinted
    tinted = []
    for y in range(c.height):
        for x in range(c.width):
            r, g, b, a = px[x, y]
            if a and (min(r, b) - g) > 45 and r > 120 and b > 120:
                tinted.append((x, y))
    for x, y in tinted:
        px[x, y] = (0, 0, 0, 0)
    # drop blobs that touch the cell edge (a neighbour cell's icon reaching in)
    seen = set(); best = []; blobs = []
    for y in range(c.height):
        for x in range(c.width):
            if px[x, y][3] and (x, y) not in seen:
                blob = []; stack = [(x, y)]; seen.add((x, y))
                while stack:
                    cx, cy = stack.pop(); blob.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if 0 <= nx < c.width and 0 <= ny < c.height and (nx, ny) not in seen and px[nx, ny][3]:
                            seen.add((nx, ny)); stack.append((nx, ny))
                blobs.append(blob)
    def edge(b):
        return any(x == 0 or y == 0 or x == c.width - 1 or y == c.height - 1 for x, y in b)
    inner = [b for b in blobs if not edge(b) and len(b) > 30]
    best = [p for b in (inner or [max(blobs, key=len)]) for p in b]
    keep = set(best)
    for y in range(c.height):
        for x in range(c.width):
            if px[x, y][3] and (x, y) not in keep:
                px[x, y] = (0, 0, 0, 0)
    xs = [p[0] for p in best]; ys = [p[1] for p in best]
    return c.crop((min(xs), min(ys), max(xs) + 1, max(ys) + 1))


def fit(img, size):
    """Scale into a size x size square (premultiplied, so no magenta/black bleed),
    keep aspect, centre, then hard alpha (style guide: no partial alpha at 16/32)."""
    w, h = img.size
    s = size / max(w, h)
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    sm = img.convert("RGBa").resize((nw, nh), Image.LANCZOS).convert("RGBA")
    px = sm.load()
    for y in range(nh):
        for x in range(nw):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(sm, ((size - nw) // 2, (size - nh) // 2))
    return out


def disabled(img):
    """Greyed copy for disabled buttons: luminance, low contrast, light."""
    d = img.copy()
    px = d.load()
    for y in range(d.height):
        for x in range(d.width):
            r, g, b, a = px[x, y]
            if a:
                l = int(0.3 * r + 0.59 * g + 0.11 * b)
                l = int(128 + (l - 128) * 0.45) + 18
                px[x, y] = (l, l, l, a)
    return d


def save(img, name):
    img.save(os.path.join(OUT, name), optimize=True)


made = []
for i, name in enumerate(NAMES):
    if not name:
        continue
    col, row = i % COLS, i // COLS
    cell = sh.crop((col * CW + 4, row * CH + 4, (col + 1) * CW - 4, (row + 1) * CH - 4))
    art = cut(cell)
    for size in SIZES[name]:
        f = fit(art, size)
        save(f, f"{name}_{size}.png"); made.append(f"{name}_{size}.png")
        if size == 32 and name in DISABLED:
            save(disabled(f), f"{name}_{size}_off.png"); made.append(f"{name}_{size}_off.png")
    print(name, "art", art.size)

# 32 px icons shown in the toolbar: names the CSS uses
for src, dst in (("lock_closed_32.png", "security_32.png"), ("lock_closed_32_off.png", "security_32_off.png")):
    Image.open(os.path.join(OUT, src)).save(os.path.join(OUT, dst), optimize=True)
    made.append(dst)

# ---- 96 px throbber sheet, scaled from the 256 px brand sheet (25 cells) ----
T256 = os.path.join(PUB, "art/brand_v1/throbber/256/throbber_256_sheet.png")
t = Image.open(T256).convert("RGBA")
n = t.width // 256
cells = []
for k in range(n):
    c = t.crop((k * 256, 0, (k + 1) * 256, 256)).resize((96, 96), Image.LANCZOS)
    cells.append(c)
sheet96 = Image.new("RGBA", (96 * n, 96), (0, 0, 0, 0))
for k, c in enumerate(cells):
    sheet96.paste(c, (k * 96, 0))
# palette-quantize to keep the file small (one shared palette => no shimmer between frames)
q = sheet96.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
q.save(os.path.join(OUT, "throbber_96_sheet.png"), optimize=True)
cells[0].convert("RGB").quantize(palette=q, dither=Image.Dither.NONE).save(
    os.path.join(OUT, "throbber_96_idle.png"), optimize=True)
made += ["throbber_96_sheet.png", "throbber_96_idle.png"]
print("throbber cells", n, "sheet", sheet96.size)

# 8x zoom preview for the stray-pixel check
big = Image.new("RGBA", (11 * 40, 80), (216, 216, 216, 255))
x = 0
for name in NAMES:
    if not name:
        continue
    f = Image.open(os.path.join(OUT, f"{name}_32.png")) if name != "folder" else Image.open(os.path.join(OUT, "folder_24.png"))
    big.alpha_composite(f.convert("RGBA"), (x + 4, 4))
    if name in DISABLED:
        big.alpha_composite(Image.open(os.path.join(OUT, f"{name}_32_off.png")).convert("RGBA"), (x + 4, 44))
    x += 40
big.resize((big.width * 4, big.height * 4), Image.NEAREST).save(os.path.join(PREV, "icons_32_zoom4.png"))
print("made", len(made), "files")
