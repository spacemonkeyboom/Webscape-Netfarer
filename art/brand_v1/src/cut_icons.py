"""Cut grok_raw/icons_v1/sheet.png into keyed parts and the Netfarer app icons."""
import numpy as np
from PIL import Image
from brandlib import RAW, MAGENTA, out, key_colour, trim, square, downscale
import os

sheet = Image.open(os.path.join(RAW, "icons_v1", "sheet.png")).convert("RGB")
# boxes measured from the sheet (x0, y0, x1, y1), with a small magenta margin
BOX = {
    "icon_big":   (92, 65, 377, 353),
    "icon_small": (564, 135, 720, 294),
    "w":          (904, 133, 1146, 316),
    "globe":      (92, 430, 377, 720),
    "glint":      (942, 493, 1106, 665),
}
parts = {}
for name, box in BOX.items():
    im = trim(key_colour(sheet.crop(box), MAGENTA), pad=1)
    parts[name] = im
    im.save(out("parts", f"{name}.png"))
# star tile is opaque: crop inside its edge
tile = sheet.crop((504, 443, 779, 720))
tile.save(out("parts", "star_tile.png"))

# --- app icons (Haiku sizes) ---
big = square(parts["icon_big"], 0.04)
small = square(parts["icon_small"], 0.04)
for s in (128, 64):
    downscale(big, (s, s)).save(out("icons", f"netfarer_{s}.png"))
downscale(big, (256, 256)).save(out("icons", "netfarer_256.png"))
for s in (32, 16):
    downscale(small, (s, s), crisp=True).save(out("icons", f"netfarer_{s}.png"))
print({k: v.size for k, v in parts.items()})
