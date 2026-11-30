#!/usr/bin/env python3
# Webscape emblem v5. The W is drawn here so the letter stays exact.
# The Earth texture is art/earth/earth.png. Not a Netscape mark.

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
EARTH = ROOT / "art" / "earth" / "earth.png"
FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
NAVY = np.array([0x00, 0x32, 0x62], np.float32)
FRAMES = 32
DURATION = 80


def load_earth():
    im = Image.open(EARTH).convert("RGB")
    im = im.resize((1024, 512), Image.Resampling.LANCZOS)
    tex = np.asarray(im).astype(np.float32)
    seam = 28
    right = tex[:, -seam:].copy()
    left = tex[:, :seam].copy()
    fade = np.linspace(0, 1, seam, dtype=np.float32).reshape(1, seam, 1)
    tex[:, -seam:] = right * (1 - fade) + left * fade
    return tex


def sample(tex, u, v):
    h, w, _ = tex.shape
    x = (u % 1.0) * w
    y = np.clip(v, 0, 0.999) * h
    x0 = np.floor(x).astype(np.int32) % w
    y0 = np.floor(y).astype(np.int32)
    y1 = np.clip(y0 + 1, 0, h - 1)
    x1 = (x0 + 1) % w
    fx = (x - x0)[..., None]
    fy = (y - y0)[..., None]
    return (
        tex[y0, x0] * (1 - fx) * (1 - fy)
        + tex[y0, x1] * fx * (1 - fy)
        + tex[y1, x0] * (1 - fx) * fy
        + tex[y1, x1] * fx * fy
    )


def sphere(tex, size, turn, with_w):
    n = size
    yy, xx = np.mgrid[0:n, 0:n]
    cx = cy = (n - 1) / 2.0
    radius = n * 0.34
    x = (xx - cx) / radius
    y = (cy - yy) / radius
    z2 = 1.0 - x * x - y * y
    on = z2 >= 0
    z = np.sqrt(np.clip(z2, 0, None))
    light = np.array([0.42, 0.55, 0.72], np.float32)
    light /= np.linalg.norm(light)
    shade = np.clip(x * light[0] + y * light[1] + z * light[2], 0, 1)
    lon = np.arctan2(x, z) + turn * math.tau
    lat = np.arcsin(np.clip(y, -1, 1))
    color = sample(tex, lon / math.tau + 0.5, 0.5 - lat / math.pi)
    lit = color * (0.42 + 0.70 * shade)[..., None]
    lit += (np.clip(shade, 0, 1) ** 36)[..., None] * 55
    rgb = np.zeros((n, n, 3), np.float32)
    alpha = np.zeros((n, n), np.float32)
    rgb[on] = np.clip(lit[on], 0, 255)
    alpha[on] = 255

    rad = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    glow = np.clip(1 - np.abs(rad - radius) / (radius * 0.09), 0, 1)
    glow *= np.clip((rad - radius * 0.86) / (radius * 0.2), 0, 1)
    atm = np.array([126, 196, 255], np.float32)
    a = (glow * 0.85)[..., None]
    rgb = rgb * (1 - a * (alpha[..., None] / 255)) + atm * a
    alpha = np.clip(alpha + glow * 210, 0, 255)

    bg = _sky(n, with_w)
    out = bg * (1 - alpha[..., None] / 255) + rgb * (alpha[..., None] / 255)
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")
    if with_w:
        _draw_w(im, turn)
        _draw_comet(im, turn)
    return im


def _sky(n, rich):
    yy, xx = np.mgrid[0:n, 0:n]
    cx = cy = (n - 1) / 2.0
    d = np.sqrt(((xx - cx) / n) ** 2 + ((yy - cy) / n) ** 2)
    t = np.clip(d * 1.6, 0, 1)[..., None]
    deep = np.array([4, 12, 32], np.float32)
    edge = np.array([0, 28, 62], np.float32)
    sky = deep * (1 - t) + edge * t
    if rich:
        rng = np.random.default_rng(160)
        for _ in range(28):
            sx, sy = rng.integers(0, n, size=2)
            sky[sy, sx] = np.array([210, 220, 245], np.float32)
    return sky


def _draw_w(im, turn):
    n = im.size[0]
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype(FONT, int(n * 0.40))
    text = "W"
    box = draw.textbbox((0, 0), text, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    x = (n - tw) / 2 - box[0]
    y = (n - th) / 2 - box[1] - n * 0.02
    draw.text(
        (x, y),
        text,
        font=font,
        fill=(255, 255, 255),
        stroke_width=max(2, n // 48),
        stroke_fill=(0, 50, 98),
    )


def _draw_comet(im, turn, scale=1.0):
    # One pass per loop, crossing the middle of the globe.
    u = (turn + 0.08) % 1.0
    if u < 0.18 or u > 0.62:
        return
    p = (u - 0.18) / 0.44
    n = im.size[0]
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    x = n * (0.18 + 0.64 * p)
    y = n * (0.46 + 0.04 * math.sin(p * math.pi))
    colors = [(167, 139, 250), (103, 232, 249), (250, 204, 21)]
    for i in range(14, 0, -1):
        t = i / 14
        px = x - n * 0.34 * t * scale
        py = y - n * 0.05 * t
        col = colors[i % 3]
        r = max(1, int(n * 0.016 * (1.5 - t) * scale))
        od.ellipse((px - r, py - r, px + r, py + r), fill=(*col, int(210 * (1 - t * 0.7))))
    hr = max(2, int(n * 0.028 * scale))
    od.ellipse((x - hr, y - hr, x + hr, y + hr), fill=(255, 255, 255, 230))
    im.paste(Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB"))


def save_gif(frames, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=DURATION,
        loop=0,
        optimize=True,
        disposal=2,
    )


def main():
    tex = load_earth()
    big = []
    small = []
    for i in range(FRAMES):
        turn = i / FRAMES
        big.append(sphere(tex, 192, turn, True))
        small.append(sphere(tex, 64, turn, False).resize((32, 32), Image.Resampling.LANCZOS))
        print("frame", i, flush=True)
    hero = sphere(tex, 512, 0.0, True)
    out = ROOT / "art"
    hero.save(out / "emblem" / "emblem_still.png")
    save_gif(big, out / "emblem" / "emblem.gif")
    save_gif([f.resize((192, 192), Image.Resampling.LANCZOS) for f in big], out / "throbber" / "throbber_192.gif")
    save_gif([f.resize((48, 48), Image.Resampling.LANCZOS) for f in big], out / "throbber" / "throbber_48.gif")
    save_gif(small, out / "emblem" / "globe.gif")
    small[0].resize((64, 64), Image.Resampling.NEAREST).save(out / "emblem" / "globe_still.png")
    # A strip of four frames so the motion can be checked without playing the gif.
    strip = Image.new("RGB", (192 * 4, 192), (0, 20, 48))
    for k, idx in enumerate((0, 8, 16, 24)):
        strip.paste(big[idx], (k * 192, 0))
    strip.save(out / "emblem" / "emblem_frames.png")
    print("wrote", out / "emblem" / "emblem_still.png")


if __name__ == "__main__":
    main()
