# Webscape Netfarer

<p align="center"><img src="art/brand_v1/throbber/256/throbber_256.gif" alt="The animated Netfarer emblem: a white W over a turning Earth, with a gold glint" width="160"></p>

**Webscape Netfarer** is a web browser based on Mozilla Firefox, made for the
[Beacon](https://github.com/spacemonkeyboom/Beacon-OS) operating system (a Haiku-compatible
OS for RISC-V boards and other hardware). It is **not tied to Beacon**: the patches, build notes
and artwork here are meant to be usable by any Haiku-family distribution, or anyone else who
wants a classic-styled Firefox fork.

> Based on Mozilla Firefox; not affiliated with or endorsed by Mozilla.
> Not affiliated with Netscape. All artwork is AI-generated with Grok (xAI).

<p align="center"><img src="docs/screenshots/netfarer-0.5-jupiter-youtube.png" alt="Netfarer 0.5 with the retro interface playing YouTube on a Milk-V Jupiter running Beacon" width="860"><br>
<em>Netfarer 0.5 playing YouTube on a Milk-V Jupiter (SpacemiT K1) running Beacon</em></p>

<p align="center"><img src="art/brand_v1/previews/brand_board.png" alt="Netfarer brand set: splash card, app icons, wordmarks, and the retro browser window mockup" width="860"></p>

Mozilla requires a modified Firefox to be rebranded. That is why this browser is
Webscape Netfarer and does not use the Firefox name or logos. We hope other
projects can make use of our code.

Another tree can continue from [docs/PICKUP.md](docs/PICKUP.md). It has the board commands, the confirmed media results, and the files worth copying.

## Status (December 2026): Netfarer 0.5, smooth video on five boards (after loading)

**Netfarer 0.5** is the current release
([releases](https://github.com/spacemonkeyboom/Webscape-Netfarer/releases),
notes: [RELEASE-NOTES-0.5.md](RELEASE-NOTES-0.5.md)). It will ship in Beacon 0.7.1 as its
default browser. Beacon 0.7 ships Netfarer 0.2-7 and Beacon 0.6 ships 0.2-4.

Boards (all riscv64, under Beacon):

| Board | SoC | H.264 decoder | Video layer |
|---|---|---|---|
| StarFive VisionFive 2 | JH7110 | Wave511 (`h264_wave511`) | `dc8200_overlay` |
| StarFive VisionFive 2 Lite | JH7110S | Wave511 | `dc8200_overlay` |
| Orange Pi RV | JH7110 | Wave511 | `dc8200_overlay` |
| Orange Pi RV2 | SpacemiT K1 | Linlon VPU (`h264_linlon`, new in 0.5) | `saturn_overlay` (new in 0.5) |
| Milk-V Jupiter | SpacemiT K1 | Linlon VPU (`h264_linlon`, new in 0.5) | `saturn_overlay` (new in 0.5) |

* **Page loading is slow. While a page is still loading, video stutters. Once loading
  finishes, video is smooth on all five boards** (Orange Pi RV, VisionFive 2, VisionFive 2
  Lite, Orange Pi RV2, Milk-V Jupiter; tested by the user, December 14, 2026).
* **Hardware H.264 on the SpacemiT K1** (new in 0.5): the Orange Pi RV2 and the Milk-V Jupiter
  now decode H.264 on the K1's video engine (confirmed on the RV2 with decoder logs). On the
  Jupiter, YouTube played over Wi-Fi with sound.
* **Video on the hardware video layer** on both SoCs, through Beacon's generic
  `/dev/misc/video_overlay` device (on by default; `NETFARER_VIDEO_OVERLAY=0` turns it off).
* **WebGL 1 on the GPU** through OpenGL ES 2.0 and EGL (since 0.2-6; needs Beacon's Mesa
  26.2.8-110 or later, in Beacon 0.7).
* **Lighter first launch**: a fresh profile loads YouTube in about 48 s instead of 60 s
  (0.2-7).
* **Still slow:** big pages take 30-45 s or more on these boards; YouTube's own JavaScript
  needs about 36-42 s on a JH7110 even with a warm profile. Video stutters until the page
  has finished loading.
* uBlock Origin is bundled; there are two looks, Modern and Retro (`Netfarer --retro`).
* Known cosmetic issue: the bundled `libavcodec` embeds its configure line, which contains a
  build-machine path. It will be cleaned up at the next FFmpeg rebuild.

<p align="center"><img src="docs/screenshots/netfarer-0.5-jupiter-youtube-2.png" alt="Netfarer 0.5 with the retro interface playing a YouTube music video on a Milk-V Jupiter running Beacon" width="860"><br>
<em>Netfarer 0.5 playing a YouTube video on a Milk-V Jupiter (SpacemiT K1) running Beacon</em></p>

## Earlier: Netfarer 0.2-4 (ships in Beacon 0.6)

**Netfarer 0.2-4 ships in [Beacon 0.6](https://github.com/spacemonkeyboom/Beacon-OS/releases/tag/v0.6)**.
What was new then, measured numbers, and what was and was not tested on hardware:
[RELEASE-NOTES-0.2-4.md](RELEASE-NOTES-0.2-4.md).

* **YouTube's watch page loads in about 45 seconds instead of about 4 minutes**, on the same
  board at the same clock. The cause was one bug in the riscv64 JavaScript compiler: it kept
  re-walking an ever-longer chain of jumps (patch `beacon-ion-0004`).
* **YouTube became usable** on the three JH7110 boards: H.264 decoded by the Wave511 and shown
  on the display's overlay plane.
* **uBlock Origin is bundled.** Its button is in the Extensions menu.
* Faster JavaScript on cores without hardware support for unaligned reads (`beacon-ion-0001`,
  `0003`), Zba/Zbb in the JIT, no crash on quit, a new launcher, a `.hpkg`, and an opt-in retro
  1997-style interface (`Netfarer --retro`).

### How fast is it now

Orange Pi RV (JH7110, 1.5 GHz) under Beacon, December 4, 2026:

| Page | Before | 0.2-4 |
|---|---|---|
| YouTube watch page, until fully loaded | 234-254 s | **about 45 s** |
| Wikipedia | | 27-28 s |
| GitHub | | 31-33 s |
| BBC | | 34-36 s |

Netfarer has two looks. **Modern** is the standard Firefox-style interface with Netfarer
names (the default). **Retro** is a 1997-style interface with a big toolbar and the W globe
(`Netfarer --retro`, `netfarer-retro`, or Deskbar > Applications > Netfarer Retro; its own
profile). Switching themes inside the browser is coming later.

Modern:

<p align="center">
  <img src="docs/screenshots/0.2-4/netfarer-youtube.png" alt="Netfarer playing a YouTube video on an Orange Pi RV under Beacon" width="860">
</p>
<p align="center">
  <img src="docs/screenshots/0.2-4/netfarer-bbc-news.png" alt="BBC News in Netfarer" width="420">
  <img src="docs/screenshots/0.2-4/netfarer-news24-australia.png" alt="Australian news site News24 (skynews.com.au now opens it) in Netfarer" width="420">
</p>
<p align="center">
  <img src="docs/screenshots/0.2-4/netfarer-dw.png" alt="DW in Netfarer" width="420">
  <img src="docs/screenshots/0.2-4/netfarer-haiku-os.png" alt="haiku-os.org in Netfarer" width="420">
</p>

Retro:

<p align="center">
  <img src="docs/screenshots/0.2-4/netfarer-retro-youtube.png" alt="Netfarer retro interface playing a YouTube video" width="860">
</p>
<p align="center">
  <img src="docs/screenshots/0.2-4/netfarer-retro-bbc-news.png" alt="BBC News in the Netfarer retro interface" width="860">
</p>

**Coming next:** more page-load speed, ready-made uBlock Origin filter lists, and a switch
between the retro and modern looks inside the browser.

Earlier pictures: the December 4 test build with the retro interface ([docs/screenshots/0.2](docs/screenshots/0.2/)),
and the November 30 first release (software VP9 playback of Action Retro's "NetBSD is Literally Magic"):

<p align="center">
  <img src="docs/yt-action-retro-2026-11-30.png" alt="Webscape Netfarer on an Orange Pi RV playing the start of an Action Retro video on YouTube" width="860">
</p>

The first GUI launch crashed in `js::jit::InitializeJit()`. Haiku returns `EFAULT` when the JIT's 2 GiB reservation uses an address hint outside the Sv39 user range, instead of ignoring the hint. The fix is in `firefox/patches/beacon-firefox-160.0.1-riscv64.patch` (on Haiku the hint is null and the kernel places the reservation) and in the 0.2 libxul; `firefox/mmapfix.so` is still preloaded by the launcher because every board test ran with it.

| Part | State |
|---|---|
| Firefox 160.0.1 cross-build for riscv64 Haiku/Beacon | Built. Runs on the Orange Pi RV HDMI display |
| riscv64 portability patch | xptcall, JIT instruction-cache flush, wasm signal context, platform string, and the JIT mmap hint |
| On the board, November 30 | YouTube playback works and is very slow (software). Headless screenshot mode is not supported on Haiku |
| riscv64 JIT fixes (`beacon-ion-0001` to `0004`) | Misaligned reads done bytewise (U74), no quadratic jump chains: YouTube load 234-254 s to about 45 s on the board |
| Video on the DC8200 overlay plane (`beacon-overlay-0002`) | On by default with Beacon's `dc8200_overlay` driver v2; tested on the Orange Pi RV |
| Generic video layer (`beacon-overlay-0003`), 0.5 | `/dev/misc/video_overlay` on the JH7110 (`dc8200_overlay`) and the SpacemiT K1 (`saturn_overlay`); video smooth after loading on all five boards (user test, December 14) |
| Hardware H.264 on the SpacemiT K1 (Linlon VPU), 0.5 | `h264_linlon` in the bundled `libavcodec`; bit-exact with software; YouTube hardware-decoded and smooth on the Orange Pi RV2; YouTube with sound on the Milk-V Jupiter |
| WebGL 1 on the GPU (0.2-6 and later) | OpenGL ES 2.0 through EGL; about 47-55 fps on the WebGL 1 test page on the JH7110 boards with Beacon 0.7; no WebGL 2, no antialiasing |
| uBlock Origin 1.77.4 | Bundled (GPL v3, unmodified), button in the Extensions menu |
| Hardware H.264 (Wave511, JH7110), December 4 | Decoder output matches software frame for frame; `libavcodec` with `h264_wave511` in the 0.2 bundle ([ffmpeg/](ffmpeg/)). Tested on the Orange Pi RV only |
| Haiku compositor + one-copy present (`firefox/patches/beacon-present-*`), December 4 | 720p local video 21 fps (was about 6). On by default (`beacon-perf-0001`) |
| YouTube with uBlock Origin | Plays, hardware H.264; watch page loads in about 45 s (0.2-4; was about 4-4.5 minutes) |
| Retro interface v2 (`firefox/retro/v2/`), December 4 | Runs on the board in Firefox 160; Search/Security buttons (JS layer) not seen there yet. Not in a release package yet: the packages (0.2-4 to 0.5) ship the stage 1 retro files (`firefox/retro/stage1/`) |
| Netfarer 0.2-4 bundle and `.hpkg` | Built; the `.hpkg` ships in Beacon 0.6 and runs on all three boards |
| Netfarer 0.5 bundle and `.hpkg` | Built; will ship in Beacon 0.7.1 |
| Netfarer branding (names, icons, Mozilla services off) | done as a patch (`firefox/patches/beacon-netfarer-branding.patch`, generator in `firefox/branding/`); a sweep of leftover "Firefox" strings is still to do |
| Classic UI + animated W emblem, small Webscape globe in the modern bar | new brand set done (`art/brand_v1`, December 4). The retro interface (profile CSS + optional JS; the packages ship `firefox/retro/stage1/`, v2 is in `firefox/retro/v2/`) is opt-in and runs on the board; stage 2 (built in, View menu toggle) is a draft patch. The modern interface is the stock Firefox UI with Netfarer names and icon |
| Qt shell prototype (`qt-shell/`) | runs on Beacon with Qt 5 and Qt 6; UI preview only, no web engine |

## What's here

- `firefox/`: the build recipe notes for riscv64 Haiku (`BUILD.md`, `mozconfig_riscv64`,
  `PROVENANCE.md`, `STATUS.md`, `PATCHES.md` for the patch order), `retro/` (the retro interface) and `patches/`, applied on top of Firefox 160.0.1 with the
  Haiku platform patchset from HaikuPorts (see `PROVENANCE.md` for the exact revision; that
  patchset is not redistributed here).
- `art/brand_v1/`: the current brand set: Webscape, Netfarer and Webscape Netfarer wordmarks,
  app icons (16 to 256 px), the W-globe throbber (32, 64 and 256 px), the splash/About card,
  retro window and toolbar mockups, and `STYLE-GUIDE.md`. Art by Grok; `src/` holds the
  scripts that crop, scale and assemble it. Research notes: `docs/BRANDING-RESEARCH.md`.
- `art/` (older folders): the first emblem, throbber (with comets) and toolbar icons, plus
  `CREDITS-log.txt` with how each was made.
- `RELEASE-NOTES-0.5.md`: the current release notes (earlier: `RELEASE-NOTES-0.2-4.md`,
  and `RELEASE-NOTES-0.2.md` for the internal 0.2 step).
- `ffmpeg/`: the FFmpeg 4.3 `h264_wave511` and `*_linlon` patches (LGPL), build scripts and
  test tool.
- `tools/release/`: the scripts that assemble the release bundle and the `.hpkg`
  (`make_release.sh`, `repack_0.5.sh`), the shipped launchers, prefs and policies (`src/`), and
  [ATTRIBUTES.md](tools/release/ATTRIBUTES.md) on keeping the Haiku icon attributes in the package.
- `qt-shell/`: the original Qt widgets prototype of the Netfarer interface, with the Classic
  and Compact layouts (Compact is the default; View > Classic switches and is remembered).
- `docs/`: the design notes and UI mockups. The mockups predate the decision to base Netfarer
  on Firefox, so they still mention Qt WebEngine.

## Planned features

- **Classic and Compact interfaces** in the Qt shell, switchable at any time. The Firefox build's chrome is the remaining piece.
- **Animated W emblem** on the Classic toolbar, and a small spinning Webscape globe on the modern bar (View > Webscape globe, on by default).
- Mozilla's online services off by default: telemetry, studies, crash reporting, the updater,
  Pocket, sponsored content and Sync. Add-ons from Mozilla's add-on site still work.
- Tracks Firefox ESR for security updates.

## Licenses

- Our own code, build notes, scripts and artwork: [MIT](LICENSE).
- Patches that change Mozilla source files are under the
  [Mozilla Public License 2.0](https://mozilla.org/MPL/2.0/), the same as the files they modify.
- FFmpeg changes (`ffmpeg/`) are under the LGPL like FFmpeg (the new driver ioctl headers are MIT); the bundled `libavcodec` is built
  with `--enable-version3`, so it is LGPL v3.
- The bundled uBlock Origin is GPL v3 (Raymond Hill and contributors), shipped unmodified;
  notice in the bundle's `legal/UBLOCK-ORIGIN.txt`.
- Firefox and the Firefox logo are trademarks of the Mozilla Foundation and are not used here.

## Using it in your own distribution

You're welcome to. Please keep the "not affiliated" lines in the About window, and don't use
Mozilla's trademarks in your build. If you fix something, a pull request is appreciated.
