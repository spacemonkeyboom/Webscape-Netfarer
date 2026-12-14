> Copied from the working folder nf-retro_v1 for publication. Here: `stage1/` = `profile/`, `page/`, `app/`, `go-retro.sh` (board test launcher, paths under /boot/home/nf), `cut_icons.py`; `stage2/` = the draft patch. The release bundle uses `Netfarer --retro` instead of go-retro.sh. Screenshots (`shots/`) and the test rig are not copied.

> **Version 2** (Firefox 160 fixes, bigger toolbar, Grok icon set) is in [v2/](v2/); see `v2/NOTES.md`.

> **What ships:** the Netfarer release packages (0.2-4 to 0.5) contain the **stage 1** files below (`stage1/`, byte for byte; `NOTES.md` in the package is an earlier copy of this file). Version 2 is not in a release package yet.

# nf-retro_v1: the Netfarer Retro interface (2026-12-04)

Target: `netfarer-pub_v1/art/brand_v1/mockups/retro_window.png` + `STYLE-GUIDE.md`.
The modern interface stays stock Firefox. Retro is opt-in: it uses a separate profile
(stage 1), or a View-menu toggle (stage 2, draft).

## Stage 1: profile chrome, no Firefox rebuild

| Part | Works with | Notes |
|---|---|---|
| Grey 1997 panels, 1 px white/#989898/#6C6C6C bevels, no radius/shadow/blur | CSS | |
| Big labelled buttons (icon above text): Back Forward Reload Home Print Stop | CSS | Reload and Stop both shown (stock shows one). Stop greys out when idle; Back/Forward grey when unavailable (greyed PNGs, no CSS filter). Pressed = sunken, content moves 1 px down-right |
| **Search** and **Security** buttons | JS | Firefox has no such widgets. Search = `SearchUIUtils.webSearch`; Security = Page Info, Security tab. Without JS their slots are empty and the row closes up |
| W-globe throbber in a sunken well, far right | CSS | 64 px sheet, `steps(24)`, 100 ms/frame, loops cells 1-24, cell 0 when idle. Runs only while the selected tab loads (`#reload-button[displaystop]` via `:has()`). Checked: idle frames identical, loading frames differ, static again after load. `prefers-reduced-motion` shows the idle frame |
| Clicking the throbber opens the Beacon page | JS | CSS-only well is a pseudo-element, not clickable |
| Row 2: Bookmarks button (folder) + "Location:" + sunken field | CSS | The field padlock follows Firefox's security state (closed / open / broken padlock) |
| Personal toolbar with underlined links | CSS + `bookmarks.html` | Beacon News, Haiku, RISC-V, Software. Imported by Firefox itself on a NEW profile only (go-retro.sh copies it only when there is no places.sqlite) |
| Classic tabs (navy selected tab, white text, "+" box at the far right) | CSS | No favicons/spinners in tabs (mockup + CPU). Close box only on the selected tab |
| Status bar: padlock well, royal-blue progress meter, text ("Document: Done") | JS | Fed by progress-listener events only (no timers). CSS-only: Firefox's floating status text is restyled as a grey box at the bottom-left; no lock, no meter |
| Menu bar always shown | `xulstore.json` | |
| Live switch Retro <-> stock look | CSS + JS | The whole sheet is in `@media -moz-pref("netfarer.retro.enabled")`. Flipping the pref in about:config switches at once (tested both ways); the JS also hides its buttons and status bar |

What CSS/JS cannot match (honest differences, see `shots/`):
- Menu bar is Firefox's: File Edit View **History** Bookmarks Tools Help (mockup: Go, Window).
- No dropdown arrow at the right of the Location field (Firefox has no history dropmarker any more; a fake one would do nothing).
- Labels use the system UI font at 12-13 px, so the buttons are smaller than the mockup. The mockup is drawn at roughly 1.4x scale.
- The Location field padlock shows for file:/about: pages too (Firefox marks them as local/secure). The status-bar padlock is blank for non-http pages.
- The status text shows Firefox's own messages (host name while loading, link targets on hover), then "Document: Done".
- Firefox 14x on the laptop: while you type in the Location field, the results panel is full width (Firefox's own sizing). FF 160 uses a popover instead, and the `[breakout]` rules do not apply there.

## Performance (slow CPU, software WebRender)
No blur, shadows, filters, opacity effects or transitions (`transition: none` on the toolbox).
The inner bevel line is two solid-colour gradient strips, which are plain rectangles. No idle
animation. The throbber is a 64x64 background-position step at 10 fps, only while loading.
Tab spinners, loading bursts and favicons are hidden. Prefs: `toolkit.cosmeticAnimations.enabled=false`,
smooth scroll off, tab hover previews off, blank new tab. The status bar writes the DOM only
when the whole-percent value or the text changes. Images are 200 KB in total (one 88 KB throbber sheet).
`:has()` is used once, for the throbber, on the nav-bar subtree only.

## Firefox 160 specifics (NOT tested on 160: it can't run on the laptop and I did not build it)
- **Nova:** FF 160 turns on the "Nova" redesign by default (`browser.nova.enabled`, 72 CSS files).
  The retro `user.js` sets it to **false**, so the retro profile uses the classic chrome that the CSS was
  tested against on 140. The modern profile keeps the default.
- The overflow trap: Firefox adds up the widths of all toolbar items as if they were in one row, and moves
  the extras into the (hidden) overflow menu. Row-2 items are `position: sticky` (same layout here),
  and the overflow check skips them. Re-check this first on 160 if Print or Security go missing.
- 160's urlbar is `html:moz-urlbar` with a popover. The "Location:" label sits in the container's
  padding, so it works either way. If the field looks wrong on 160, look at `#urlbar-container` / `#urlbar-background` first.
- `-moz-pref()` media queries are allowed in user sheets (servo: chrome rules are on for non-author origins), checked in 160 source.
- Autoconfig in 160: `general.config.sandbox_enabled` defaults to true only on beta/release channels.
  Our stub sets it to false explicitly, so it works either way. No Netfarer patch uses autoconfig.

## The JS layer: how it loads without a rebuild
Autoconfig is the standard "userChromeJS" route. go-retro.sh copies two tiny files into the app folder
(`/boot/home/nf/netfarer/`):
- `defaults/pref/nf-retro-autoconfig.js` sets `general.config.filename=nf-retro.cfg`, obscure 0, sandbox off
- `nf-retro.cfg` waits for each browser window's `browser-delayed-startup-finished`, then loads
  `<profile>/chrome/nf-retro.uc.js`, **only** if that profile has `netfarer.retro.enabled=true`
  and the file exists. The normal nf-profile has neither, so it is unaffected.
To run CSS only: `NF_NOJS=1 sh go-retro.sh`. To remove the JS layer, delete those two files from the
app folder (nothing else references them).

## Files
- `profile/user.js`: the switch pref, layout (`browser.uiCustomization.state`), Nova off, perf prefs, home page, board basics from nf-vid_v4
- `profile/chrome/userChrome.css`: the theme
- `profile/chrome/nf-retro.uc.js`: the optional JS layer
- `profile/chrome/images/`: 32 px toolbar icons + greyed `_off` copies, folder 16/20, padlocks
  (closed / open / broken, 16 and 24), throbber sheets 64 and 32 + idle frames
- `profile/xulstore.json` (menu bar on), `profile/bookmarks.html` (personal toolbar links)
- `app/`: the autoconfig stub (see above)
- `page/welcome.html`: local retro home page (banner + What's New, like the mockup)
- `go-retro.sh`: the board launcher (modelled on nf-vid_v4/go.sh). `board-install.sh` + `nf-retro_v1.tar`: the one-line board install
- `stage2/netfarer-retro-stage2.patch` + `stage2/copy-retro-images.sh`: the built-in design (draft)
- `shots/`: laptop screenshots + side-by-side comparisons with the mockup
- `src/cut_icons.py`: cuts the icons from the art (no drawing). `src/laptop_*.sh`, `src/test_slow_server.py`: the test rig
- `art/grok_raw/locks_v1/`: the one new Grok sheet (open + broken padlock) and its prompt

## Art provenance
- Toolbar icons, folder and closed padlock: **cut from the approved Grok mockup**
  (`brand_v1/grok_raw/retro_v1/retro.png`) by `src/cut_icons.py`. It crops, keys out the #D8D8D8 face,
  scales to 32 px with hard alpha, and makes greyed copies (desaturate + lighten). No pixels are drawn in code.
- Throbber: `brand_v1/throbber/64` and `/32` sheets, unchanged.
- New: one batched Grok sheet (open padlock + broken padlock), made with the safe-run steps (empty
  scratch folder holding only prompt.txt, marker, changed-file list, `python3 -I` check). Grok only ran
  image_gen and one JPEG-to-PNG save in its folder. Logged in `~/beacon/netfarer/art/credit_log.txt`. No 402.
- The 32 px icons have no 2x versions yet (the mockup crops are about 45 px). A 64 px set would need a new Grok sheet.

## Stage 2 (design, patch not applied or built)
`stage2/netfarer-retro-stage2.patch` (`patch -p1 --dry-run` passes against pristine 160.0.1 files):
- `browser/themes/shared/netfarer-retro/retro.css` = the same userChrome.css (relative image URLs still work),
  registered in `jar.inc.mn` with the PNGs (`copy-retro-images.sh` copies the binaries, which are not in the patch).
- `browser.xhtml` links the sheet last. It does nothing until `netfarer.retro.enabled` is true.
- `browser/base/content/netfarer-retro.js` (loaded from `browser-main.js`): the stage-1 per-window code, plus
  **View > Retro Interface** (checkbox). The toggle saves the user's modern nav-bar layout, bookmarks-toolbar
  visibility and menu-bar state, applies the retro layout, and flips the pref. Toggling back restores the
  saved state. Default `pref("netfarer.retro.enabled", false)` goes into the branding prefs (that hunk applies on top of the branding patch).
- Left for later: the menu label in Fluent; real built-in widgets in `CustomizableWidgets.sys.mjs` instead of
  `createWidget`; whether to switch `browser.nova.enabled` with the toggle (it may need a restart);
  a 2x icon set.

## Board test
See the report / below:
1. On the laptop, put `board-install.sh` (as `nf-retro.sh`) and `nf-retro_v1.tar` in the receiver's folder (any local web server, here `<laptop-ip>:8765`).
2. On the board: `curl -s <laptop-ip>:8765/nf-retro.sh | sh`
3. Next time: `sh /boot/home/nf/retro/go-retro.sh` (CSS only: `NF_NOJS=1 sh /boot/home/nf/retro/go-retro.sh`).
Log: `/boot/home/nf/retro/run.log`. The profile is `/boot/home/nf/retro-profile`. Delete that folder to start fresh.
