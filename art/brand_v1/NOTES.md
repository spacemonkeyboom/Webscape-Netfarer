# brand_v1 notes

Made 2026-12-04.

## How the art was made
- **All artwork is Grok image_gen output** (via grok-bridge). Each call ran in a new, empty
  scratch folder, and its prompt said not to run other commands or touch other files. The changed
  files were listed after each run, and the image was checked with `python3 -I` before it was
  copied. Raw results and their `prompt.txt` are in `grok_raw/`:
  - `icons_v1/sheet.png`: globe+W icon, small icon, W alone, globe alone, star tile, gold glint
  - `words_v1/sheet.png`: the three wordmarks, light and dark
  - `splash_v1/splash.png`: splash/About card
  - `retro_v1/retro.png`: retro full-window UI (16:9)
  Four generations in total, with no retakes. Each one is logged in `~/beacon/netfarer/art/credit_log.txt`.
- The throbber's turning globe surface is the earlier Grok Earth map `art/earth/earth.png`
  (logged 2026-11-30), wrapped on a sphere by `src/make_throbber.py`, in the same way as anim_v4 and
  emblem v5.
- **Scripts in `src/` only cut, key out the magenta backdrop, scale, quantise/dither, trace
  outlines and assemble frames and mockups.** Rebuild everything with `src/make_all.sh`.

## Edits made by script (so nobody is surprised)
- Retro window: Grok invented the sentence "Webscape Netfarer 2.1 is now available for RISC OS"
  and the domain "beacon-os.org". The script replaces them with
  "Webscape Netfarer now runs on the Orange Pi RV." and the real GitHub URL, set in Liberation
  Serif and Sans. It also pastes the real W-globe throbber into the toolbar well, in place of
  Grok's wireframe-globe placeholder.
- 16/32 px icons and the 32 px throbber: the W is re-rendered from the Grok W as a hard mask with
  a 1 px navy ring, because plain downscaling turned it into mush at those sizes.

## Code-drawn drafts
No code-drawn artwork was made before the switch to Grok (2026-12-04), so nothing is superseded.

## Known limits / next ideas
- `icons/netfarer.svg` is an SVG wrapper around the 256 px raster. The painted globe has
  no honest pure-vector form. True vectors: `icons/netfarer_w_silhouette.svg` and the
  wordmark `*.svg` files (one-colour tracings). The W silhouette keeps the Grok W's pixel
  steps.
- Retro mockup status bar says "Document: Done" while the throbber animates (as in the Grok art).
- `src/__pycache__/` is a Python by-product and safe to ignore.
- Not wired into Firefox yet. The retro theme (chrome CSS + these assets) is later work.
