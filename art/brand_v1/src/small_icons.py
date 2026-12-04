"""16/32 px app icons: the Grok globe and the Grok W, reduced with hard edges.
The W is reduced to a coverage mask, filled with the W's own white and given a
1 px navy outline (the same navy as the Grok W's outline), so it stays readable."""
import numpy as np
from PIL import Image
from scipy import ndimage
from brandlib import out, downscale, square

NAVY = (12, 30, 78)
WHITE = (246, 246, 250)
SHADE = (196, 204, 222)


def w_mask(w, ww, wh, thr):
    a = np.asarray(w)[..., 3].astype(float) / 255
    m = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((ww, wh), Image.BOX)) / 255
    return m >= thr


def small_icon(size, wfrac, thr, globe, w, dy=0):
    G = downscale(square(globe, 0.02), (size, size), crisp=True)
    ww = round(size * wfrac)
    wh = round(ww * w.height / w.width)
    m = w_mask(w, ww, wh, thr)
    c = np.asarray(G).copy()
    x0, y0 = (size - ww) // 2, (size - wh) // 2 + dy
    big = np.zeros((size, size), bool); big[y0:y0 + wh, x0:x0 + ww] = m
    ring = ndimage.binary_dilation(big, np.ones((3, 3))) & ~big
    # bevel: bottom-right edge pixels of the W one step darker
    br = big & ~np.roll(np.roll(big, -1, 0), -1, 1)
    c[ring] = NAVY + (255,)
    c[big] = WHITE + (255,)
    if size >= 32:
        c[br] = SHADE + (255,)
    return Image.fromarray(c, "RGBA")


if __name__ == "__main__":
    globe = Image.open(out("parts", "globe.png"))
    w = Image.open(out("parts", "w.png"))
    small_icon(16, 0.70, 0.45, globe, w).save(out("icons", "netfarer_16.png"))
    small_icon(32, 0.68, 0.5, globe, w, dy=1).save(out("icons", "netfarer_32.png"))
