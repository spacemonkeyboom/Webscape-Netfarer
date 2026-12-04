"""Mockups. The splash card and the retro window are Grok images
(grok_raw/splash_v1, grok_raw/retro_v1). This script only:
  - corrects two wrong text strings Grok invented in the retro window (a made-up
    "2.1 ... for RISC OS" sentence and a made-up domain), set in Liberation
    Sans/Serif (SIL OFL 1.1) to match;
  - pastes our real W-globe throbber into the toolbar's throbber well;
  - writes still PNGs, an animated APNG/GIF, and the toolbar crop."""
import os
from PIL import Image, ImageDraw, ImageFont
from brandlib import RAW, out
import make_throbber as T

FONTS = "/usr/share/fonts/truetype/liberation"
sans = ImageFont.truetype(os.path.join(FONTS, "LiberationSans-Regular.ttf"), 23)
serif = ImageFont.truetype(os.path.join(FONTS, "LiberationSerif-Regular.ttf"), 25)

# ---- splash / About ----
sp = Image.open(os.path.join(RAW, "splash_v1", "splash.png")).convert("RGB")
sp.save(out("mockups", "splash_about_2x.png"))
sp.resize((sp.width // 2, sp.height // 2), Image.LANCZOS).save(out("mockups", "splash_about_1x.png"))

# ---- retro window ----
rw = Image.open(os.path.join(RAW, "retro_v1", "retro.png")).convert("RGB")
d = ImageDraw.Draw(rw)
d.rectangle((392, 209, 1036, 241), fill=(253, 253, 253))           # old URL text
d.text((395, 225), "https://github.com/spacemonkeyboom/Beacon-OS", font=sans,
       fill=(24, 24, 24), anchor="lm")
d.rectangle((30, 484, 780, 519), fill=(253, 253, 252))             # invented sentence
d.text((37, 510), "Webscape Netfarer now runs on the Orange Pi RV.", font=serif,
       fill=(20, 20, 20), anchor="ls")

WELL = (1118, 98, 134)        # x, y, size of the sunken throbber well (measured)
frames = []
for i in range(T.N + 1):
    f = rw.copy()
    f.paste(T.frame(WELL[2], i), WELL[:2])
    frames.append(f)
frames[0].save(out("mockups", "retro_window.png"))                # idle (frame 0)
frames[5].save(out("mockups", "retro_window_loading.png"))        # mid-glint
loop = frames[1:]
loop[0].save(out("mockups", "retro_window.apng"), save_all=True, append_images=loop[1:],
             duration=T.MS, loop=0, format="PNG")

# toolbar crop: title bar to location bar
TB = (0, 0, 1280, 252)
tb = [f.crop(TB) for f in frames]
tb[0].save(out("mockups", "toolbar.png"))
tb[1:][0].save(out("mockups", "toolbar.apng"), save_all=True, append_images=tb[2:],
               duration=T.MS, loop=0, format="PNG")
small = [f.resize((640, 126), Image.LANCZOS).quantize(256, method=Image.MEDIANCUT, dither=Image.NONE)
         for f in tb[1:]]
small[0].save(out("mockups", "toolbar_640.gif"), save_all=True, append_images=small[1:],
              duration=T.MS, loop=0)
print("ok")
