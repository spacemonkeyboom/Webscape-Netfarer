"""SVG files and preview sheets.
- icons/netfarer.svg: SVG wrapper around the 256 px Grok icon (raster inside; the
  icon's globe is painted art, so there is no honest pure-vector version of it).
- icons/netfarer_w_silhouette.svg: true vector, traced from the Grok W's mask,
  for one-colour use (stamps, monochrome, HVIF reference).
- previews/*.png: sheets for review."""
import base64
import io
import numpy as np
from PIL import Image
from scipy import ndimage
from brandlib import out
from make_wordmarks import contour_svg

# --- icon SVG wrapper ---
buf = io.BytesIO()
Image.open(out("icons", "netfarer_256.png")).save(buf, "PNG", optimize=True)
b64 = base64.b64encode(buf.getvalue()).decode()
with open(out("icons", "netfarer.svg"), "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'viewBox="0 0 256 256" width="256" height="256">\n'
            '<!-- Webscape Netfarer app icon. Grok art (brand_v1/grok_raw/icons_v1), embedded 256 px '
            'raster; see icons/netfarer_w_silhouette.svg for the vector letter. MIT. -->\n'
            f'<image width="256" height="256" xlink:href="data:image/png;base64,{b64}"/>\n</svg>\n')

# --- W silhouette (vector) ---
w = Image.open(out("parts", "w.png"))
m = ndimage.binary_fill_holes(np.asarray(w)[..., 3] > 128)
contour_svg(m, "#003262", out("icons", "netfarer_w_silhouette.svg"))


# --- previews ---
def checker_bg(size, a=(216, 216, 216)):
    return Image.new("RGB", size, a)


# icons on Haiku grey and Beacon navy, native and zoomed
icons = {s: Image.open(out("icons", f"netfarer_{s}.png")) for s in (16, 32, 64, 128)}
pv = Image.new("RGB", (900, 420), (216, 216, 216))
pv.paste((0, 50, 98), (0, 210, 900, 420))
for row, y in ((0, 20), (1, 230)):
    x = 20
    for s in (16, 32, 64, 128):
        im = icons[s]
        pv.paste(im, (x, y), im)
        x += s + 24
    for s, z in ((16, 8), (32, 4)):
        im = icons[s].resize((s * z, s * z), Image.NEAREST)
        pv.paste(im, (x, y), im)
        x += s * z + 24
pv.save(out("previews", "icons_preview.png"))

# throbber strip: idle + 12 frames at 64, and 32 at 2x
s64 = Image.open(out("throbber", "64", "throbber_64_sheet.png"))
s32 = Image.open(out("throbber", "32", "throbber_32_sheet.png"))
s256 = Image.open(out("throbber", "256", "throbber_256_sheet.png"))
tp = Image.new("RGB", (13 * 72 + 16, 72 + 72 + 270 + 16), (216, 216, 216))
for k, i in enumerate([0] + list(range(1, 25, 2))):
    tp.paste(s64.crop((i * 64, 0, i * 64 + 64, 64)), (8 + k * 72, 8))
    tp.paste(s32.crop((i * 32, 0, i * 32 + 32, 32)).resize((64, 64), Image.NEAREST), (8 + k * 72, 80))
for k, i in enumerate((0, 4, 12)):
    tp.paste(s256.crop((i * 256, 0, i * 256 + 256, 256)), (8 + k * 266, 152))
tp.save(out("previews", "throbber_preview.png"))

# brand board: splash + icon + wordmarks + toolbar
board = Image.new("RGB", (1280, 1300), (216, 216, 216))
board.paste(Image.open(out("mockups", "splash_about_1x.png")), (16, 16))
icon = icons[128]
board.paste(icon, (680, 30), icon)
board.paste(icons[64], (830, 62), icons[64])
board.paste(icons[32], (916, 78), icons[32])
board.paste(icons[16], (970, 86), icons[16])
board.paste(Image.open(out("throbber", "64", "throbber_64_idle.png")), (1010, 62))
board.paste(Image.open(out("throbber", "32", "throbber_32_idle.png")), (1090, 78))
wl = Image.open(out("wordmarks", "netfarer", "netfarer_light_transparent_512w.png"))
board.paste(wl, (680, 190), wl)
wf = Image.open(out("wordmarks", "webscape_netfarer", "webscape_netfarer_light_transparent_512w.png"))
board.paste(wf, (680, 370), wf)
nav = Image.new("RGB", (1248, 120), (0, 50, 98))
wd = Image.open(out("wordmarks", "webscape_netfarer", "webscape_netfarer_dark_transparent_512w.png"))
nav.paste(wd, (20, (120 - wd.height) // 2), wd)
wd2 = Image.open(out("wordmarks", "webscape", "webscape_dark_transparent_256w.png"))
nav.paste(wd2, (600, (120 - wd2.height) // 2), wd2)
wd3 = Image.open(out("wordmarks", "netfarer", "netfarer_dark_transparent_256w.png"))
nav.paste(wd3, (900, (120 - wd3.height) // 2), wd3)
board.paste(nav, (16, 460))
board.paste(Image.open(out("mockups", "retro_window_loading.png")).resize((1248, 702), Image.LANCZOS), (16, 590))
board.save(out("previews", "brand_board.png"))
print("ok")
