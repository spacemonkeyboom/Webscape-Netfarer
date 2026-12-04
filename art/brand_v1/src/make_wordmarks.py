"""Cut the Grok wordmarks (grok_raw/words_v1/sheet.png) into light/dark PNGs,
transparent versions, common sizes, and traced one-colour SVG silhouettes.

The full-colour bevelled wordmarks are raster art (Grok). The SVGs are a vector
tracing of their shapes (flat colour), for print, embroidery-style one-colour use
and very large sizes."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage
from brandlib import RAW, out, downscale

sheet = np.asarray(Image.open(os.path.join(RAW, "words_v1", "sheet.png")).convert("RGB")).astype(float)
PAD = 14
BOXES = {  # measured: (x0, y0, x1, y1) of the letters
    ("webscape", "light"): (32, 148, 587, 324),
    ("netfarer", "light"): (51, 354, 575, 511),
    ("webscape_netfarer", "light"): (38, 581, 584, 652),
    ("webscape", "dark"): (665, 150, 1211, 317),
    ("netfarer", "dark"): (683, 356, 1200, 504),
    ("webscape_netfarer", "dark"): (669, 582, 1210, 651),
}
BG = {"light": np.array([255, 255, 255.0]), "dark": np.array([1, 23, 62.0])}
INK = {"light": "#1c3f94", "dark": "#e8f0ff"}


def keyed(crop, bg):
    """Transparent version: soft alpha from distance to the flat background,
    un-blended colour, and solid letter interiors (bevel highlights stay opaque)."""
    d = np.abs(crop - bg).max(2)
    al = np.clip(d / 150.0, 0, 1)
    letters = ndimage.binary_fill_holes(ndimage.binary_erosion(al > 0.55, iterations=1))
    letters = ndimage.binary_dilation(letters, iterations=1) & (al > 0.4)
    al = np.where(letters, 1.0, al * 0.85)          # soft drop shadow stays soft
    rgb = (crop - (1 - al[..., None]) * bg) / np.maximum(al, 1e-3)[..., None]
    rgb = np.clip(rgb, 0, 255)
    return Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA"), letters


def contour_svg(mask, ink, path, scale=1.0):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # 4x upsample + blur so the traced outline is smooth, not pixel-stepped
    up = 4
    m = ndimage.zoom(mask.astype(float), up, order=1)
    m = ndimage.gaussian_filter(m, 1.6 * up)
    m = np.pad(m, 2)
    scale = scale / up
    h, w = m.shape
    cs = plt.contour(m, levels=[0.5])
    plt.close("all")
    d = []
    for seg in cs.allsegs[0]:
        if len(seg) < 4:
            continue
        pts = seg[::1]
        pts = pts[::3] if len(pts) > 30 else pts
        d.append("M" + " L".join(f"{(x - 2) * scale:.1f},{(y - 2) * scale:.1f}" for x, y in pts) + "Z")
    W, H = (w - 4) * scale, (h - 4) * scale
    with open(path, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" '
                f'width="{W:.0f}" height="{H:.0f}">\n'
                f'<!-- Traced from Grok art (brand_v1/grok_raw/words_v1); one-colour silhouette. MIT. -->\n'
                f'<path fill="{ink}" fill-rule="evenodd" d="{" ".join(d)}"/>\n</svg>\n')


if __name__ == "__main__":
    for (name, tone), (x0, y0, x1, y1) in BOXES.items():
        x0, y0, x1, y1 = x0 - PAD, y0 - PAD, x1 + PAD, y1 + PAD
        crop = sheet[y0:y1, x0:x1]
        base = f"wordmarks/{name}"
        opaque = Image.fromarray(crop.astype(np.uint8), "RGB")
        opaque.save(out(base, f"{name}_on_{tone}.png"))
        t, letters = keyed(crop, BG[tone])
        t.save(out(base, f"{name}_{tone}_transparent.png"))
        for wpx in (128, 256, 512):
            hpx = round(t.height * wpx / t.width)
            downscale(t, (wpx, hpx)).save(out(base, f"{name}_{tone}_transparent_{wpx}w.png"))
        # 2x vector master traced from the letter mask
        contour_svg(letters, INK[tone], out(base, f"{name}_{tone}.svg"))
        print(name, tone, t.size)
