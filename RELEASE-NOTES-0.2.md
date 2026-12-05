# Webscape Netfarer 0.2 for Beacon / Haiku riscv64 (December 4, 2026)

Tag: `netfarer-0.2` (the previous release was `netfarer-riscv64-2026-11-30`).

Netfarer is a web browser based on Mozilla Firefox 160.0.1, built for
[Beacon](https://github.com/spacemonkeyboom/Beacon-OS) and other Haiku-family systems on riscv64.
Based on Mozilla Firefox; not affiliated with or endorsed by Mozilla. Not affiliated with Netscape.
Mozilla requires a modified Firefox to be rebranded, so this browser is Webscape Netfarer and
uses no Firefox name or logo. We hope other projects can make use of our code: everything
needed to rebuild or reuse the changes is in this repository (see "Source" below).

## Screenshots (Orange Pi RV, Beacon test image, 2026-12-04)

![YouTube playing in Netfarer](docs/screenshots/0.2/netfarer-youtube-action-retro-1.png)

![Retro interface v2](docs/screenshots/0.2/netfarer-retro-haiku-os.png)

More: [docs/screenshots/0.2/](docs/screenshots/0.2/).

## What is new since 2026-11-30

- **Hardware H.264 decoding** on the StarFive JH7110 (Wave511 block) through a new FFmpeg
  decoder, `h264_wave511`, in the bundled `libavcodec.so.58`. If the Beacon driver or firmware
  is missing it falls back to software decoding by itself, so the same bundle runs everywhere.
- **New compositor and window present path** for software WebRender on Haiku
  (`RenderCompositorHaikuSWGL` + one-copy present). Local 720p video went from about 6 fps to
  21 fps on the Orange Pi RV.
- **YouTube plays.** With uBlock Origin installed, the YouTube watch page plays on the Orange Pi RV
  (hardware H.264, with subtitles). It is still slow to start: about 4.5 minutes to the first
  frame on a cold-ish profile. See "YouTube" below.
- **Performance work:** the riscv64 JIT now detects the U74's Zba/Zbb instructions on Haiku
  (it only asked Linux before); the Haiku compositor and one-copy present are built-in defaults;
  new app-wide prefs cap disk use (32 MiB HTTP cache, 32 MiB media cache, 48 MiB site storage)
  so the browser no longer fills a small SD card.
- **No more crash on quit** ("You need to have a valid app_server connection first!").
- **Retro interface v2** (opt-in): a 1997-style browser window with a big toolbar, a new Grok-made
  icon set and the W globe throbber, adjusted for Firefox 160. Start it with `Netfarer --retro`
  or `netfarer-retro`. The default stays the modern (stock Firefox) interface.
- New launcher: profiles in `~/config/settings/Netfarer`, so the app folder can live anywhere
  or be read-only. Video prefs ship as app defaults (`netfarer/defaults/pref/netfarer-beacon.js`)
  instead of a profile template.
- A Haiku package (`.hpkg`) as well as the `.tar.xz`.
- New brand icon (`art/brand_v1`) on the launcher (legacy 32/16 px Haiku icons in the `.hpkg`).

Video is still not smooth on real websites: YouTube starts slowly (see Known issues). It is a
large step from the 2026-11-30 build, not a finished daily video player.

## YouTube

What worked on the board: desktop `www.youtube.com/watch?...` with **uBlock Origin** installed
from addons.mozilla.org (it removes the ad and tracking scripts that keep the CPU busy).
Without it the page loads but the video stayed at 0:00 for 5 minutes. `m.youtube.com` loads
quickly but does not autoplay (tap the video). Opening `youtube.com/embed/...` directly gives
YouTube's error 153. uBlock Origin is not bundled (it is GPL-3.0 and a separate project);
install it from the Add-ons page.

## Tested on hardware vs not tested

All hardware tests: Orange Pi RV (StarFive JH7110, 4x U74), Beacon test image with the
`wave511_jh7110` driver (image `test-v7-splash`, 2026-12-04), HDMI display.

### Tested on hardware

| What | Result | Notes |
|---|---|---|
| Wave511 hardware H.264 decode (driver, streaming test) | Pass | Y, Cb and Cr of every frame match FFmpeg's software decoder (small clip, 720p High, 1080p High and Baseline). VPU decode 1080p about 157-199 fps |
| `libavcodec.so.58` with `h264_wave511` (the library in this bundle, "v3") | Pass | `board_avtest`: hardware and software frame checksums match; 1080p about 118 fps, 720p about 142 fps; seek OK; `BEACON_WAVE511=0` (software) OK |
| Netfarer, 720p H.264 local file, hardware decode, new compositor + one-copy present | 21.1 fps | Was 5.8-6.4 fps with the stock compositor and 13.4 fps with the new compositor alone. Colours correct. Measured with the previous build of the decoder library (v2); v3 differs only in copying frames straight into FFmpeg's buffers |
| Decode CPU in Netfarer, 720p, hardware vs software | about 5% vs about 45% | Earlier test the same day (v2 library, old compositor) |
| **YouTube watch page with uBlock Origin 1.77.4** (Action Retro, `sIerXVZZjLA`), this release's `libxul.so` | **Plays** | Wave511 stream open at 34 s, first frame and running clock at 279 s, then plays with subtitles (screenshots 15 s apart show it advancing). Frame rate not measured |
| YouTube without uBlock Origin | Stuck at 0:00 | Page renders; two content main threads busy for 5 minutes |
| `m.youtube.com` (Android user agent) | Loads fast, no autoplay | CPU idle after load |
| JavaScript benchmark (`nfbench`, offline) | Score 78.1 | Baseline JIT tier confirmed running |
| Quit while a page is loading | No crash | Crash dialog before the fix |
| Retro interface v2 on the board (Firefox 160) | Runs | Big toolbar, globe, Location bar, bookmarks row, tabs. The Search and Security buttons did not appear in that run (JS layer to check) |
| Audio (AAC in MP4/M4A, Opus in WebM), local test page | Pass | Run with the previous libxul build (present-v1b) on 2026-12-04 |
| Software video, YouTube and Rumble, audio | Plays (very slowly) | 2026-11-30 build on Beacon 0.5.x (`unified-04`); video and audio confirmed then. Not repeated with this build |

### Not tested

| What | Status |
|---|---|
| **This bundle exactly as packaged** (new `Netfarer` launcher, prefs from `defaults/pref` instead of `user.js`, profile in `~/config/settings/Netfarer`) | Not run on the board yet. Every board test above used the same libraries and libxul, launched from test scripts with the same environment |
| `.hpkg` install | Built with Haiku's `package` tool on Linux and listed; not installed on Haiku yet. Deskbar entries and the launcher icon not seen yet |
| Retro interface: JS layer on 160 (Search/Security buttons, status bar, clickable throbber) | Not seen working on the board yet |
| Audio with this exact `libxul.so` | Not re-run (passed with the previous build the same day) |
| Long video sessions | After hours of use the Beacon test driver could not get a large enough block of contiguous memory and decoding stopped with "Out of memory" until a reboot (fix in progress in the Beacon driver) |
| Window resize, scroll, fullscreen, tab switching with the new compositor | No test record |
| 1080p video inside Netfarer with the new compositor | Not measured |
| Software-only video on an image without the Wave511 driver, with this build | Not run in Netfarer (the fallback itself passed in `board_avtest`) |
| VisionFive 2 and VisionFive 2 Lite | Not tested. Same Wave511 block (Lite: JH7110S); the driver is written for it but only booted on the Orange Pi RV |
| H.265 | Not offered: Firefox does not route H.265 to FFmpeg here |
| VP9 / AV1 in hardware | Not possible: the Wave511 decodes H.264 and H.265 only |

## Requirements

- A Haiku-family system on riscv64 (Beacon 0.5.1 or newer). `gcc_syslibs` must be installed.
- About 300 MB free on the volume you install to. Note: the Beacon 0.5.x card image has a fixed
  1.4 GiB boot partition and may not have that much room left; check with `df` first.
- **For hardware video:** Beacon 0.5.2 (it ships the `wave511_jh7110` driver and the Wave511
  firmware package). On older images: the driver plus the firmware at `/boot/home/chagall.bin`.
  Without the driver, video decodes in software.
- The test boards ran with an HDMI display; Beacon's display driver on the JH7110 has no GPU
  acceleration (software rendering).

## Install

### Option A: `.tar.xz` (any folder)

```
mkdir -p /boot/home/config/non-packaged/apps
tar -xJf netfarer-0.2-riscv64.tar.xz -C /boot/home/config/non-packaged/apps
/boot/home/config/non-packaged/apps/Netfarer/Netfarer
```

Retro interface: `/boot/home/config/non-packaged/apps/Netfarer/Netfarer --retro`.
The first retro start copies a two-file autoconfig stub into the app folder for the retro JS
layer (inert for the modern profile). Use `NF_NOJS=1` to skip it.

### Option B: Haiku package

```
cp netfarer-0.2-1-riscv64.hpkg /boot/home/config/packages/
```

Then Deskbar > Applications > Netfarer (or Netfarer Retro), or `netfarer` in Terminal.
The package is read-only, so the retro interface runs CSS-only there (no Search/Security
buttons, no status bar, throbber not clickable).

Profiles and logs (both options): `~/config/settings/Netfarer/` (`profile/`, `retro-profile/`,
`netfarer.log`, `retro.log`). Logs are useful in bug reports.

## Downloads

| File | Size | SHA-256 |
|---|---|---|
| `netfarer-0.2-riscv64.tar.xz` | 86,995,064 bytes (about 300 MB unpacked) | `d86c244574b591df21998bf791e261554574c31d290e3b5a738c796e6f35c7c0` |
| `netfarer-0.2-1-riscv64.hpkg` | 116,748,995 bytes | `cc1dcd8c662066337f661fcc928ad496ceb545b54649483100cba1c9388e1fea` |
| `netfarer-0.2-riscv64-sources.tar.xz` | 581,520 bytes | `baf0a2d00eff9cfd98ec430262984eec6188a3eab6057ba7e40291b782810a13` |

`SHA256SUMS` lists the same values. `netfarer-0.2-riscv64-files.sha256` lists every file in the bundle.

## Known issues

- YouTube and other heavy pages load slowly: the page's own JavaScript keeps one CPU core busy.
  Install uBlock Origin for YouTube. More performance work is next (`-march` with Zba/Zbb and
  ThinLTO need a full rebuild).
- After long video use, hardware decoding can fail with "Out of memory" until you reboot
  (Beacon driver issue, being fixed).
- Each video frame still costs about 28 ms to put on screen (app_server copy into the uncached
  framebuffer). The next step is the JH7110 display controller's overlay plane (driver and test
  exist in Beacon; not used by Netfarer yet).
- The user agent still says `Netfarer/0.1` (compiled in); the About window says 160.0.1.
- `omni.ja` is from the 2026-11-27 build; `libxul.so` is newer (2026-12-04). They work together
  in every test so far.
- `mmapfix.so` is still preloaded. This libxul contains the source fix, but no board test ran
  without the preload.
- Headless and screenshot modes do not work on Haiku.
- Retro interface differences from the mockup (Firefox's menu names, no Location dropdown,
  smaller labels): `firefox/retro/README.md`.
- No Haiku vector (HVIF) icon yet; the package uses legacy bitmap icons on the launcher scripts.
  The `.tar.xz` has no icon attributes (`resattr -O -o Netfarer icons/netfarer-icon.rsrc` adds them).

## Environment switches

| Variable | Effect |
|---|---|
| `BEACON_WAVE511=0` | Force software H.264 |
| `NETFARER_COMPOSITOR=old` | Stock Firefox compositor instead of the Haiku one |
| `NETFARER_PRESENT_ONECOPY=0` | Old two-copy window present |
| `RISCV_EXT=rv64g` | JIT without Zba/Zbb |
| `NETFARER_JIT_INFO=1` | Print the CPU extensions the JIT found |
| `NETFARER_PRESENT_FLUSH=1` | `Flush()` instead of `Sync()` after drawing (also 21.1 fps; tearing not checked) |
| `NETFARER_COMPOSITOR_STATS=1` | Frame, composite and present timings in the log every 2 s |
| `NF_NOJS=1` | Retro interface without its JS layer |

## Source and licences

- Firefox changes (MPL 2.0): `firefox/patches/` and the order in `firefox/PATCHES.md`; build notes
  in `firefox/BUILD.md` and `firefox/PROVENANCE.md`. New in 0.2:
  `beacon-present-0001-haiku-swgl-native-compositor.patch`,
  `beacon-present-0002-haiku-present-onecopy-flush.patch`, `beacon-perf-0001` to `0003`
  (defaults, JIT extension probe, quit fix). App prefs: `firefox/prefs/netfarer-haiku.js`. Draft (not built):
  `firefox/retro/stage2/netfarer-retro-stage2.patch`.
- FFmpeg (LGPL v3, built with `--enable-version3`): `ffmpeg/` has the complete patch against
  FFmpeg 4.3, the build script and the exact configure line. Upstream:
  https://ffmpeg.org/releases/ffmpeg-4.3.tar.xz (sha256
  `1d0ad06484f44bcb97eba5e93c40bcb893890f9f64aeb43e46cd9bb4cbd6795d`).
- Retro interface stage 1 and v2 (MIT): `firefox/retro/`. Icons made with Grok (`art/CREDITS-log.txt`).
- Release scripts (MIT): `tools/release/`.
- The bundle carries the licence texts and notices in `legal/` and the patches in `source/`;
  `netfarer-0.2-riscv64-sources.tar.xz` has the same without the binaries.
- Not included: the proprietary Wave511 firmware.
