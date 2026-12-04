"""Shared helpers for brand_v1. The artwork itself is Grok-generated (see
grok_raw/*/prompt.txt and ~/beacon/netfarer/art/credit_log.txt); these helpers only
cut, key, scale, quantise and assemble it."""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # art/brand_v1
RAW = os.path.join(ROOT, "grok_raw")
ART = os.path.dirname(ROOT)                       # art/

MAGENTA = np.array([213, 5, 147], float)          # measured key colour of icons_v1


def out(*parts):
    p = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def key_colour(img, bg, lo=70.0, hi=170.0):
    """Remove a flat background colour. Soft alpha from colour distance, then
    un-blend the background out of the edge pixels (no magenta fringe)."""
    a = np.asarray(img.convert("RGB")).astype(float)
    d = np.abs(a - bg).sum(2)
    al = np.clip((d - lo) / (hi - lo), 0, 1)
    safe = np.maximum(al, 1e-3)[..., None]
    rgb = (a - (1 - al[..., None]) * bg) / safe
    rgb = np.clip(rgb, 0, 255)
    # kill any remaining magenta cast on edge pixels: magenta = R and B high, G low
    edge = (al < 0.98)[..., None]
    g = rgb[..., 1:2]
    rb = np.minimum(rgb[..., 0:1], rgb[..., 2:3])
    spill = np.clip(rb - g, 0, None) * 0.6
    rgb = np.where(edge, np.clip(rgb - np.concatenate([spill, 0 * spill, spill], 2) * 0.5, 0, 255), rgb)
    # edge pixels take the colour of the nearest solid interior pixel (no fringe)
    rgb = bleed_interior(rgb, al)
    outa = np.dstack([rgb, al * 255]).astype(np.uint8)
    return Image.fromarray(outa, "RGBA")


def bleed_interior(rgb, al, solid=0.97, steps=6):
    from scipy import ndimage
    # the outer 2 px of a JPEG-keyed sprite still carry a magenta cast: treat them
    # as edge and refill them from the solid interior
    inside = ndimage.binary_erosion(al >= solid, iterations=2)
    if not inside.any():
        return rgb
    idx = ndimage.distance_transform_edt(~inside, return_distances=False, return_indices=True)
    near = rgb[idx[0], idx[1]]
    return np.where(inside[..., None], rgb, near)


def trim(im, pad=0, thr=8):
    a = np.asarray(im)[..., 3]
    ys, xs = np.where(a > thr)
    box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0),
           min(xs.max() + 1 + pad, im.width), min(ys.max() + 1 + pad, im.height))
    return im.crop(box)


def square(im, pad_frac=0.0):
    s = int(max(im.size) * (1 + pad_frac))
    c = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    c.paste(im, ((s - im.width) // 2, (s - im.height) // 2), im)
    return c


def downscale(im, size, crisp=False, thr=128):
    """Lanczos in premultiplied space; crisp=True snaps alpha to 0/255 (1997-style
    hard edges for 16/32 px)."""
    a = np.asarray(im.convert("RGBA")).astype(float)
    al = a[..., 3:4] / 255
    pm = np.dstack([a[..., :3] * al, al * 255]).astype(np.float32)
    chans = [Image.fromarray(pm[..., i], "F").resize(size, Image.LANCZOS) for i in range(4)]
    pm2 = np.dstack([np.asarray(c) for c in chans])
    al2 = np.clip(pm2[..., 3], 0, 255) / 255
    rgb = np.clip(pm2[..., :3] / np.maximum(al2, 1e-3)[..., None], 0, 255)
    if crisp:
        al2 = (al2 * 255 >= thr).astype(float)
    return Image.fromarray(np.dstack([rgb, al2 * 255]).astype(np.uint8), "RGBA")


BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5


def ordered_quantise(rgb, palette, strength=24.0):
    """Map an RGB float array onto a palette with 4x4 Bayer ordered dither:
    the 1997 8-bit look, deterministic so animation frames do not shimmer."""
    h, w, _ = rgb.shape
    t = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]
    x = rgb + t * strength
    pal = np.asarray(palette, float)
    d = ((x[:, :, None, :] - pal[None, None]) ** 2).sum(3)
    return pal[d.argmin(2)]


def palette_from(im, n=24, mask_alpha=True):
    """Median-cut palette from the opaque pixels of a Grok sprite."""
    a = np.asarray(im.convert("RGBA"))
    px = a[a[..., 3] > 200][:, :3] if mask_alpha else a.reshape(-1, 4)[:, :3]
    strip = Image.fromarray(px.reshape(1, -1, 3).astype(np.uint8), "RGB")
    q = strip.quantize(n, method=Image.MEDIANCUT)
    pal = np.array(q.getpalette()[: n * 3]).reshape(-1, 3)
    return pal
