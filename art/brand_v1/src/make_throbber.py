"""W-globe throbber. Assembly only:
  - globe surface: the Grok equirectangular Earth (art/earth/earth.png, credit_log
    2026-11-30), clouds thinned, wrapped on a sphere and turned one full rotation;
  - colours: snapped to a palette taken from the Grok brand_v1 globe sprite, with a
    4x4 ordered dither (the 8-bit 1997 look, stable from frame to frame);
  - background: the Grok star tile; letter: the Grok W; glint: the Grok sparkle.
Frame 0 is the idle frame; frames 1..N loop (the 1990s throbber convention)."""
import os
import numpy as np
from PIL import Image
from brandlib import ART, out, downscale, ordered_quantise, palette_from
from small_icons import w_mask, NAVY, WHITE, SHADE
from scipy import ndimage

N = 24            # animated frames (plus idle frame 0)
MS = 100          # 10 fps, inside the period 6-10 fps range
TILT = np.radians(18)

earth = np.asarray(Image.open(os.path.join(ART, "earth", "earth.png")).convert("RGB")).astype(float)
EH, EW, _ = earth.shape
# thin the clouds: bright, grey pixels away from the poles become ocean/land tint
lat_of_row = (0.5 - (np.arange(EH) + 0.5) / EH) * np.pi
mx, mn = earth.max(2), earth.min(2)
cloud = np.clip((mn - 120) / 80, 0, 1) * np.clip(1 - (mx - mn) / 60, 0, 1)
cloud *= (np.abs(lat_of_row) < np.radians(62))[:, None]
ocean = np.array([20, 70, 150], float)
earth = earth * (1 - cloud[..., None] * 0.85) + ocean * cloud[..., None] * 0.85
# push toward the vivid Grok sprite colours: more saturation, brighter oceans
mean = earth.mean(2, keepdims=True)
earth = np.clip(mean + (earth - mean) * 1.7, 0, 255) * 1.12
earth[..., 2] = np.clip(earth[..., 2] * 1.15, 0, 255)

globe_sprite = Image.open(out("parts", "globe.png"))
PAL = palette_from(globe_sprite, 28)
star_tile = Image.open(out("parts", "star_tile.png")).convert("RGB")
W = Image.open(out("parts", "w.png"))
GLINT = Image.open(out("parts", "glint.png"))


def sphere(size, rot, frac=0.84, ss=3):
    """RGBA globe of diameter frac*size, turned by rot (radians)."""
    n = size * ss
    r = frac * n / 2
    yy, xx = (np.mgrid[0:n, 0:n] + 0.5 - n / 2) / r
    rr = xx ** 2 + yy ** 2
    inside = rr <= 1
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    # tilt the axis toward the viewer
    y2 = yy * np.cos(TILT) - z * np.sin(TILT)
    z2 = yy * np.sin(TILT) + z * np.cos(TILT)
    lat = np.arcsin(np.clip(-y2, -1, 1))
    lon = np.arctan2(xx, z2) - rot   # eastward: surface moves left to right
    u = ((lon / (2 * np.pi) + 0.5) % 1) * (EW - 1)
    v = (0.5 - lat / np.pi) * (EH - 1)
    col = earth[v.astype(int), u.astype(int)]
    # light from the top-left front, like the Grok sprite
    L = np.array([-0.55, -0.6, 0.58]); L /= np.linalg.norm(L)
    lam = np.clip(xx * L[0] + yy * L[1] + z * L[2], 0, 1)
    shade = 0.55 + 0.7 * lam
    spec = np.clip(lam, 0, 1) ** 24 * 70
    col = col * shade[..., None] + spec[..., None]
    # pale-blue atmosphere rim
    rim = np.clip((np.sqrt(rr) - 0.93) / 0.07, 0, 1) ** 1.5 * (0.35 + 0.65 * np.clip(-(xx + yy) * 0.7 + 0.3, 0, 1))
    col = col * (1 - rim[..., None] * 0.7) + np.array([170, 215, 255]) * rim[..., None] * 0.7
    rgba = np.dstack([np.clip(col, 0, 255), inside * 255.0])
    im = Image.fromarray(rgba.astype(np.uint8), "RGBA")
    return downscale(im, (size, size))


def quantise(im):
    a = np.asarray(im).astype(float)
    q = ordered_quantise(a[..., :3], PAL, strength=28)
    return Image.fromarray(np.dstack([q, a[..., 3]]).astype(np.uint8), "RGBA")


def letter(size, wfrac):
    ww = round(size * wfrac)
    wh = round(ww * W.height / W.width)
    if size <= 32:   # crisp pixel letter with a navy ring (see small_icons.py)
        m = w_mask(W, ww, wh, 0.5)
        mm = np.zeros((wh + 2, ww + 2), bool); mm[1:-1, 1:-1] = m
        ring = ndimage.binary_dilation(mm, np.ones((3, 3))) & ~mm
        br = mm & ~np.roll(np.roll(mm, -1, 0), -1, 1)
        c = np.zeros((wh + 2, ww + 2, 4), np.uint8)
        c[ring] = NAVY + (255,); c[mm] = WHITE + (255,); c[br] = SHADE + (255,)
        return Image.fromarray(c, "RGBA")
    return downscale(W, (ww, wh))


def glint_band(L, t, width):
    """Brighten the W's pixels inside a diagonal band at position t (0..1)."""
    a = np.asarray(L).astype(float)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = (xx + yy * 0.6) / (w + h * 0.6) - t
    k = np.clip(1 - np.abs(d) / width, 0, 1) * (a[..., 3] > 0)
    a[..., :3] = a[..., :3] * (1 - k[..., None] * 0.6) + np.array([255, 255, 255]) * k[..., None] * 0.6
    return Image.fromarray(a.astype(np.uint8), "RGBA"), k


def frame(size, i):
    bg = star_tile.resize((size, size), Image.LANCZOS if size > 64 else Image.BOX).convert("RGBA")
    if size <= 64:   # keep stars as crisp single pixels
        bg = Image.fromarray(np.asarray(bg), "RGBA")
    rot = 0.0 if i == 0 else 2 * np.pi * (i - 1) / N
    g = quantise(sphere(size, rot))
    if size <= 32:
        g.putalpha(Image.fromarray(((np.asarray(g)[..., 3] >= 128) * 255).astype(np.uint8)))
    bg.alpha_composite(g)
    L = letter(size, 0.72)
    # glint: frames 1-7 sweep the W (motion inside the first 5-8 frames)
    if 1 <= i <= 7:
        L, k = glint_band(L, -0.1 + (i - 1) / 6 * 1.2, 0.16 if size > 32 else 0.1)
    x0 = (size - L.width) // 2
    y0 = (size - L.height) // 2 + max(1, size // 32)
    bg.alpha_composite(L, (x0, y0))
    if 3 <= i <= 6 and size >= 32:
        s = max(7, round(size * (0.28 if i in (4, 5) else 0.2)))
        gl = downscale(GLINT, (s, s), crisp=size <= 32)
        # sparkle rides the upper-right serif of the W
        cx = x0 + int(L.width * (0.35 + 0.15 * (i - 3)))
        cy = y0 + int(L.height * 0.05)
        bg.alpha_composite(gl, (min(max(cx - s // 2, 0), size - s), max(cy - s // 2, 0)))
    return bg.convert("RGB")


def save_anim(frames, path_png, path_gif, ms=MS):
    loop = frames[1:]
    loop[0].save(path_png, save_all=True, append_images=loop[1:], duration=ms, loop=0, format="PNG")
    pal = [f.quantize(256, method=Image.MEDIANCUT, dither=Image.NONE) for f in loop]
    pal[0].save(path_gif, save_all=True, append_images=pal[1:], duration=ms, loop=0, disposal=1)


if __name__ == "__main__":
    for size in (32, 64, 256):
        frames = [frame(size, i) for i in range(N + 1)]
        sheet = Image.new("RGB", (size * (N + 1), size))
        for i, f in enumerate(frames):
            sheet.paste(f, (i * size, 0))
        d = f"throbber/{size}"
        sheet.save(out(d, f"throbber_{size}_sheet.png"))     # frame 0 = idle, then 1..24
        frames[0].save(out(d, f"throbber_{size}_idle.png"))
        save_anim(frames, out(d, f"throbber_{size}.apng"), out(d, f"throbber_{size}.gif"))
        print(size, sheet.size)
