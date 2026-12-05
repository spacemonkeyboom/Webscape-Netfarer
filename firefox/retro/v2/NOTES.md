# nf-retro_v2: Netfarer Retro interface, bigger toolbar + Firefox 160 fixes (2026-12-04)

Copied from `nf-retro_v1` (left untouched). Target: `netfarer-pub_v1/art/brand_v1/mockups/retro_window.png`
+ `STYLE-GUIDE.md`. Stage 1 (profile chrome, no rebuild) + updated stage-2 patch draft.

## 1. Bigger 1997 toolbar (mockup proportions at 1x)
The mockup is a 1280x720 drawing at about 1.2x. v2 uses **mockup x 0.83 = 1x**, so a 32 px icon sits in its
button the way the mockup's 40 px icon does (checked in `shots/compare_toolbar_proportions.png`).

| Part | v1 | v2 | mockup (drawing px) |
|---|---|---|---|
| Big buttons (min) | 62x54, 12 px label | **86x76**, 16 px label, 10 px gaps | 105x92, ~20 px label |
| Icons | 32 px cut from the mockup | **32 px, new Grok sheet** | ~40 |
| Bookmarks button / Location row | 28 px, 13 px text | **40 px**, folder 24 px, 16 px text, field 38 px, URL 17 px, padlock 24 px | 48 |
| Personal toolbar links | 13 px | **16 px**, 34 px row | ~20 |
| Tabs | 22 px, 13 px | **31 px**, 16 px, 130-220 px wide | 36 |
| Menu bar | 22 px | **30 px**, 16 px | 40 |
| Throbber | 64 px in a 68 px well | **96 px** globe in a 120 px navy well (both rows) | ~120 globe |
| Status bar | 26 px, 16 px lock | **58 px**, 32 px padlock in a 56x50 sunken well, 26 px meter (60%), text right-aligned | 80 |

Font: `"Noto Sans"` (Haiku's UI font, on the board) then Liberation Sans / DejaVu Sans. All rows are
1 px bevels, no radius/shadow/blur. Checked crisp at 1:1 and 3x zoom on a 1920x1080 window.

## Art: one batched Grok sheet (standing order: no code-drawn graphics)
- `art/grok_raw/toolbar_v2/sheet.png` + `prompt.txt`: ONE image_gen call, 4x3 grid on magenta: Back, Forward,
  Reload, Home, Search, Print, Stop, Bookmarks folder, closed / open / broken gold padlock (12th cell empty).
  No retake, no 402. Safe-run steps: new empty scratch folder with only prompt.txt, marker file, changed-file
  list (`/usr/bin/find -newer marker -mmin ... ! -newermt <now+1min>`; only Grok's own session files and the
  sheet changed; Grok ran one JPEG-to-PNG conversion in its folder), `python3 -I src/check_sheet.py` (real PNG,
  1280x720, no text chunks, 80% magenta), then copied here and logged in `~/beacon/netfarer/art/credit_log.txt`.
- `src/cut_icons_v2.py` only crops, keys magenta (drops edge-touching blobs from neighbour cells and pink
  fringe), scales premultiplied with hard alpha, and makes the greyed `_off` copies (desaturate + lighten).
  Scan: 0 semi-transparent and 0 pink pixels in every icon; 4x zoom sheet in `art/preview_v2/`.
- `throbber_96_sheet.png`: the brand 256 px sheet scaled to 96 px by script, one shared 128-colour palette
  (68 KB; no shimmer between frames).
- Images no longer used by the CSS were moved (not deleted) to `art/unused_images/`.
  Package images: 22 files, 97 KB (v1: 31 files, 200 KB).

## 2. Firefox 160 compatibility (read from ff160 source, not built)
Checked `browser.xhtml`, `navigator-toolbox.inc.xhtml`, `browser-box.inc.xhtml`, `main-popupset.inc.xhtml`,
`components/urlbar/content/UrlbarInputBase.mjs`, `components/tabbrowser/content/tab.mjs`, `status-panel.js`,
`browser-trustPanel.js`, `CustomizableUI.sys.mjs`, `themes/shared/{urlbar.css,urlbar/variables.css,
tabbrowser/tabs.css,tabbrowser/tab.tokens.css,tabbrowser/content-area.css,identity-block/identity-block.css,
toolbarbutton-icons.css}`, `app/profile/firefox.js` against Firefox 140.11 ESR's omni.ja.

Changes made:
1. **JS layer would have died on 160**: `resource:///modules/CustomizableUI.sys.mjs` no longer exists (160:
   `moz-src:///browser/components/customizableui/CustomizableUI.sys.mjs`). v1's uc.js threw on its first line,
   so on 160 there would be no Search/Security buttons, no clickable throbber, no status bar. Now uses the
   window's lazy `CustomizableUI` global (both versions), with an import fallback. Same fix (twice) in the
   stage-2 `netfarer-retro.js`.
2. **Location field background**: 140 `#urlbar-background` (id) -> 160 `div.urlbar-background` (class, light
   DOM of `html:moz-urlbar`). Selector is now `:is(#urlbar-background, #urlbar > .urlbar-background)`.
3. **Results popup**: 160 uses a popover anchored to the input, `[popover-open]` (not `[breakout-extend]`), and a
   "joint background" that grows 24 px down with a clip-path and a 14 px box-shadow. Neutralised with the 160
   variables (`--urlbar-input-growth-open-*`, `--urlbar-background-overhang-open`,
   `--urlbar-background-box-shadow-open`, `--chrome-box-shadow`, `--urlbarview-margin-*`, radii) plus
   `#urlbar[popover-open] > .urlbar-background { inset: 0; clip-path: none }` and a flat `.urlbarView-background`.
   The 140 `[breakout]` rules stay for the laptop test.
4. **Trust panel** (`browser.urlbar.trustPanel.featureGate`, default **true** in 160) hides the classic padlock and
   shows an animated shield/tracker pill. Retro `user.js` sets it false (and breach alerts off); the CSS also maps
   `#trust-icon-container.secure/.scanning/.insecure/.warning/.breached` to the three padlocks and hides the
   label/counters, in case the pref is ignored.
5. **Renamed theme variables** (160 token names), now set next to the 140 names: `--toolbar-background-color`,
   `--toolbar-text-color`, `--toolbox-background-color(-inactive)`, `--toolbox-text-color(-inactive)`,
   `--toolbox-background-image`, `--toolbar-field-background-color-focus`, `--toolbar-field-text-color(-focus)`,
   `--toolbar-field-border-color-focus`, `--toolbarbutton-background-color-hover/-active`,
   `--toolbarbutton-outline-color-hover/-active`, `--tab-background-color-selected`, `--tab-box-shadow-selected`,
   `--urlbar-box-background-color(-hover/-focus)`, `--urlbar-background-color(-focus)`, `--urlbar-border-radius`,
   `--urlbarview-border-radius`, `--urlbarview-background-color-selected/-hover`, `--urlbarview-text-color-selected/-hover`,
   `--panel-background-color`, `--panel-text-color`, `--panel-box-shadow`, `--panel-box-shadow-margin`,
   `--urlbar-container-padding-block`, `--urlbar-height`.
6. Tabs: `--tab-block-margin` -> `--tab-margin-block`; new `.tab-group-line`, `.tab-note-icon`,
   `.tab-note-icon-overlay` hidden; `#pinned-tabs-container` (separate strip in 160) kept flat;
   `#vertical-tabs-newtab-button` hidden.
7. `#taskbar-tabs-favicon` (new `html:img` in 160's nav-bar) hidden.
8. Status panel (CSS-only mode): 160 fades `[type="overLink"]` with opacity transitions -> `transition: none`.
9. `browser.touchmode.auto=false` (160 derives it from Nova at startup).
10. Unchanged in 160, verified: all toolbar ids used (nav-bar, nav-bar-customization-target, back/forward,
   stop-reload/reload/stop, home, bookmarks-menu-button, urlbar-container, identity-box + its state classes,
   PersonalToolbar, TabsToolbar, tabbrowser-tabs/-arrowscrollbox, new-tab-button, statuspanel(-label), #browser),
   `#reload-button[displaystop]` (throbber trigger), tab markup classes, toolbar overflow rule (still skips
   non-static/relative items, CustomizableUI.sys.mjs:8051), CustomizableUI kVersion 28,
   `SearchUIUtils.webSearch`, `BrowserCommands.pageInfo`, `openTrustedLinkIn`,
   `browser-delayed-startup-finished`, `.searchmode-switcher` class (160: a `moz-button`), menubar markup.
- **Nova**: the retro profile keeps `browser.nova.enabled=false` (160's `@media not -moz-pref("browser.nova.enabled")`
  classic paths are all still present). The Nova token variables are overridden too, but **Retro with Nova on is not
  checked**.

## 3. Laptop test (Firefox 140.11 ESR; 160 cannot run on the laptop)
Own Xvfb `:58`, throwaway profile + Firefox copy in the scratchpad (autoconfig needs the app folder), slow test
server on 127.0.0.1:8766 (`src/test_slow_server.py`). Scripts: `src/laptop_run_test.sh`, `src/laptop_seq.sh`
(throbber checks), `src/laptop_shots.sh`, `src/make_compare.py`. Results, 1280x720 and 1920x1080, JS and CSS-only:
throbber static when idle, animates while loading, static again after load (all runs); Search/Security/status bar
present with JS; CSS-only row closes up as before. All test processes stopped afterwards.

Shots (`shots/`): `compare_full.png` (mockup vs ours, 2x2), `compare_toolbar_1to1.png`,
`compare_toolbar_proportions.png` (ours scaled to the mockup height, comparison only), `compare_statusbar.png`,
`compare_v1_v2.png`, plus `retro_*` single shots (1280 and 1920). v1's shots are in `shots/v1_shots_copy/`.

### Remaining differences (honest)
- **Absolute size**: at 1:1 ours is ~0.83 of the mockup drawing (by design: 32 px icons at 1x). On a 1920-wide
  window the eight buttons fill ~40% of the width; the mockup's fill ~75% of its 1280 px. Going further means
  48 px icons (a new sheet) or blurry scaling.
- Menu bar is Firefox's: File Edit View **History** Bookmarks Tools Help (mockup: Go, Window).
- No dropdown box at the right of the Location field; Firefox's reader/star icons show there instead.
- Mockup labels look a little heavier (its font is a bitmap-ish Arial); ours is Noto Sans regular.
- The field padlock is "closed" for file:, about: and http://127.0.0.1 pages (Firefox treats them as secure /
  local). The status-bar padlock follows the real scheme (blank for non-http, open for http).
- Status text shows Firefox's own messages ("Transferring data from ..."), then "Document: Done".
- On the laptop the bookmarks toolbar fills in only ~1 min after a new profile's first start (Places import);
  board timing unknown.
- Firefox 160 itself was not run: the 160 fixes above come from reading the source.

## 4. Performance
Same rules: no blur, shadows, filters, opacity or transitions (now also on `#statuspanel`); nothing animates when
idle (checked by pixel compare); the only animation is a 96x96 background-position step at 10 fps while the
selected tab loads (`:has()` once, nav-bar subtree). Trust-panel animations are avoided by turning it off.
The status bar writes the DOM only when the percent or text changes. Package: `nf-retro_v2.tar` ~180 KB
(v1 225 KB).

## Stage 2 (patch draft, not applied or built)
`stage2/netfarer-retro-stage2.patch` regenerated (`patch -p1 --dry-run` passes on the ff160 tree files):
retro.css = v2 userChrome.css, jar.inc.mn lists the 22 v2 images, netfarer-retro.js uses the window's
`CustomizableUI`. `stage2/copy-retro-images.sh` copies the PNGs. Still open: whether the toggle should flip
`browser.nova.enabled` and the trust panel (the CSS handles the trust icon either way), Fluent label, real
CustomizableWidgets entries, a 2x (64 px) icon set.

## Board (scp)
Laptop: `scp nf-retro_v2.tar user@<board-ip>:/boot/home/nf/`
Board: `cd /boot/home/nf && mkdir -p retro && cd retro && tar xf ../nf-retro_v2.tar && sh go-retro.sh`
Next time: `sh /boot/home/nf/retro/go-retro.sh` (CSS only: `NF_NOJS=1 sh /boot/home/nf/retro/go-retro.sh`).
Log: `/boot/home/nf/retro/run.log`. Profile `/boot/home/nf/retro-profile` (kept; user.js/CSS/JS/images refresh
every start).

## Shot caveat + package (added at hand-off)
- The 1280 JS comparison shots (`compare_*.png`, `retro_js_*_1280.png`) were taken just before the button gap
  went from 5 px to 10 px (final CSS). Final-CSS shots: `retro_js_idle_1920x1080_final.png`,
  `retro_cssonly_idle_1280_final.png`, `retro_cssonly_loading_1280_final.png`. The last automated rerun of the
  full JS sequence stalled on the laptop (typing into the Location field under Xvfb) and was stopped.
- CSS-only mode: the empty Search/Security slots leave a double (20 px) gap between Home/Print/Stop.
- `nf-retro_v2.tar` 184,320 bytes, SHA-256 1d630f9cfafc79a5304daa5604ca9d15b2dff3886c10c8cc16f898b401f47164.
