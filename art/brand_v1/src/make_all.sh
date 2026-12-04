#!/bin/sh
# Rebuild every brand_v1 output from grok_raw/ (and art/earth/earth.png).
# Needs python3 with Pillow, numpy, scipy, matplotlib. Takes about 1-2 minutes.
set -e
cd "$(dirname "$0")"
python3 cut_icons.py        # keyed parts/ + icons 64/128/256
python3 small_icons.py      # icons 16/32 (crisp, outlined W)
python3 make_throbber.py    # throbber/32, 64, 256
python3 make_wordmarks.py   # wordmarks/
python3 make_mockups.py     # mockups/ (splash, retro window, toolbar)
python3 make_svg_and_previews.py   # icons/*.svg, previews/
