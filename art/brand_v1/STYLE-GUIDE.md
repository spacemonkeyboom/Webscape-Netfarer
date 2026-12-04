# Webscape Netfarer: brand_v1 style guide

**Goal:** it should look and feel like 1997 and run like 2027. Late-90s and period-correct, but
clean on a HiDPI screen. Background research: `../../docs/BRANDING-RESEARCH.md`.

## Names
- **Webscape**: the maker and suite brand. **Netfarer**: the browser.
  **Webscape Netfarer**: the full name, used on the splash, in About and in the window title.
- Lockup: a small, letter-spaced "Webscape" (or "WEBSCAPE" on the splash) beside or above a
  large "Netfarer" (see `wordmarks/webscape_netfarer`).
- Never use "Navigator", "Communicator", "Netscape", "Firefox" or the Mozilla marks. About
  must keep the lines "Based on Mozilla Firefox. Not affiliated with Mozilla." and
  "Not affiliated with Netscape."

## Two interfaces
- **Retro** is the themed option: the 1997 look this guide describes. Mockup:
  `mockups/retro_window.png` (animated: `retro_window.apng`).
- **Modern** is the stock Firefox UI with Netfarer branding (names, icon, wordmark) and
  nothing more. It needs no mockup and gets no retro styling.
  The DESIGN.md Classic/Compact naming maps onto this: Classic = retro theme,
  Compact = modern stock UI.

## Palette (sampled from the brand_v1 art)

| Role | Hex | Where |
|---|---|---|
| Beacon navy (brand) | `#003262` | trims, dark wordmark background |
| Deep space | `#01164D` to `#011A57` (bottom) | throbber/splash sky, a gentle dithered gradient |
| Banner navy | `#001C56` | page banners, active tab `#072D7E` |
| W outline | `#09114C` | 1 px (small) or 2-3 px (large) ring around the W |
| W face | `#F2EDED` with a cool grey bevel `#C4CCDE` at the bottom right | letter |
| Ocean | `#0D48AF` | globe |
| Land | `#68934A` (green), `#BFA96E` (tan) | globe |
| Atmosphere rim | `#AAD7FF` | thin rim, lit side only |
| Gold glint | `#DFAC22` with a white core | sparkle, small accents only |
| Royal blue (progress, links) | `#103FA2` | progress meter, selection |
| Panel grey | `#D8D8D8` | Haiku/BeOS panel face (deliberately not Win95 `#C0C0C0`) |
| Bevel light / dark | `#FFFFFF` / `#989898`, outer edge `#6C6C6C` | controls |

Rules: limited ramps (3-5 steps per hue), **ordered 4x4 Bayer dither** for gradients and globe
shading (texture, not noise: it must not shimmer between frames), no translucency in chrome,
gold only as a small accent.

## Bevels
- Light comes from the **top-left**. Raised control: 1 px white on the top/left, 1 px
  `#989898` on the bottom/right, with an optional outer `#6C6C6C` on the bottom/right for big buttons.
  Sunken (text fields, throbber well, progress meter): the same colours, reversed.
- Big toolbar buttons are **raised all the time** (the Navigator 2/3 style, as in the mockup).
  Optionally they can be flat until hovered (the 1997 "coolbar" style). Pressed = sunken, with the
  content moved 1 px down-right.
- At 2x, use 2 px bevels, never a blurred 1 px.
- No rounded corners on bevelled controls. Window tabs follow Haiku (yellow tab).

## Icon grid
- Haiku sizes: 16, 32, 64 and 128 (+ a 256 master) in `icons/`.
- **16 and 32** are pixel icons: hard alpha (no partial transparency), the W as a solid mask
  with a 1 px navy ring, a globe with at most about 12 colours. Design them per size, never
  by scaling a big one down.
- **64 and up**: anti-aliased edges are allowed, and dither texture is kept.
- The globe fills about 96% of the square. The W is about 70% of the square's width, centred
  optically (1 px low at 32).
- Toolbar icons for retro mode are 32x32 at 1x (64x64 at 2x), drawn in 3/4 "chunky" style with
  the label underneath in a small sans (Haiku's UI font) at 1x.
- The future HVIF icon should follow `icons/netfarer_w_silhouette.svg` for the letter shape
  (traced from the Grok W, so it keeps the W's pixel steps).

## Throbber (W-globe)
- Sizes: **32** (compact/text-only toolbar), **64** (retro "Picture & Text" toolbar), **256**
  (splash/About). Files: `throbber/<size>/throbber_<size>_sheet.png` (horizontal strip),
  `_idle.png`, `.apng`, `.gif`.
- **25 cells: cell 0 = idle, cells 1-24 = loop.** Play 1→24, then loop back to 1, skipping 0.
  Show 0 when nothing is loading. This is the 1990s convention.
- **100 ms per frame (10 fps)**: one full turn of the globe per 2.4 s. The Earth turns eastward
  (the surface moves left to right).
- Motion starts at once: the glint sweeps the W on frames 1-7, with the sparkle on 3-6, so even a
  short load shows life. Every frame looks complete on its own (a stalled frame must look fine).
- The throbber sits at the **far right of the top-most toolbar**, in a sunken well as tall as
  the toolbar. Clicking it opens the Beacon home page.
- Respect "reduce motion": show the idle frame.

## Typography
- Wordmarks: bevelled bold serif (raster art) or the traced one-colour SVGs.
- Retro UI text: Haiku's UI font at small sizes. Where the platform allows, use crisp, lightly
  hinted rendering at 1x. Mockup text corrections used Liberation Sans and Liberation Serif
  (SIL OFL 1.1).

## Splash / About
`mockups/splash_about_{1x,2x}.png`: a landscape card in a thin raised grey frame, with a deep-space
gradient and a few stars. The big W-globe is on the left. The lockup ("WEBSCAPE" over
"Netfarer") is on the right, then "Version x.y for Beacon", the not-affiliated line and a status
line ("Loading..."). The About window reuses the card and adds the licence/credits list below it.

## Tracker and Deskbar (later; no code changes now)
These are directions for later work, so the whole desktop shares one 1997 look:
- **Same bevel rules and panel grey `#D8D8D8`.** Deskbar's tray gets a sunken well like the
  throbber's. Tracker's status bar copies the Netfarer status bar (sunken fields, a royal-blue
  progress meter for copy and move operations).
- **Deskbar**: keep the vertical top-right layout. The leaf menu button can show a
  small W-globe-style animated "busy" glyph while apps launch, using the same idle/loop convention
  and 10 fps. Team entries get raised 1 px bevels, and the active entry is shown sunken.
- **Tracker**: optional "classic" window decoration with Netfarer-style labelled toolbar
  buttons (Back, Forward, Parent, Home, Find) at 32 px with text under them. Icon view uses 32x32
  pixel icons at 1x (designed per size, as above). Selection colour is royal blue `#103FA2` with
  white text.
- Navy `#003262` and gold appear only as accents (selection, the progress meter, the busy
  glyph). The Haiku yellow window tab stays.
- Everything has a real 2x asset. Nothing is upscaled with blur.
