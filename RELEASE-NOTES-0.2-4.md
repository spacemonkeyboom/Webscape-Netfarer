# Webscape Netfarer 0.2-4 for Beacon / Haiku riscv64 (December 2026)

Tag: `netfarer-0.2-4`. The previous published release was
`netfarer-riscv64-2026-11-30`. The 0.2, 0.2-2 and 0.2-3 builds were internal
steps toward this release, so their changes are included below.

Webscape Netfarer is a web browser based on Mozilla Firefox 160.0.1, built for
[Beacon](https://github.com/spacemonkeyboom/Beacon-OS) and other Haiku-family
systems on riscv64. Based on Mozilla Firefox; not affiliated with or endorsed
by Mozilla. Not affiliated with Netscape. Mozilla requires a modified Firefox
to be rebranded, so this browser is called Webscape Netfarer and uses no
Firefox name or logo. We hope other projects can make use of our code.

**Netfarer 0.2-4 ships in [Beacon 0.6](https://github.com/spacemonkeyboom/Beacon-OS/releases/tag/v0.6)**
and is its default browser. For other Haiku-family riscv64 systems, see the
downloads below.

## In short

* **YouTube's watch page loads in about 45 seconds instead of about 4
  minutes**, on the same board at the same clock. The cause was one bug in
  the riscv64 JavaScript compiler.
* **YouTube is now usable**: hardware H.264 decoding on the JH7110, shown
  on the display's overlay plane. The video is watchable on all three Beacon
  boards (Orange Pi RV, VisionFive 2 Lite, VisionFive 2). It is admittedly
  slow: the page takes about 45 seconds, and faster loads are the next goal.
* **uBlock Origin is bundled.** Its button is in the Extensions menu.
* **Deskbar shows Netfarer's own icon while it runs.**

## What's new in 0.2-4 (since the 2026-11-30 release)

### Speed

* **The JIT no longer builds "quadratic" branch chains** (patch
  `beacon-ion-0004`). While compiling big scripts, the riscv64 JavaScript
  compiler kept re-walking an ever-longer list of jumps to the same
  place, so the work grew with the square of the script size. On YouTube one
  CPU core sat at 100% for about 4 minutes, almost all of it spent there.
  Now each new jump is added in one step. YouTube's load time went from
  234-254 s to about 45 s.
* **No more slow misaligned reads in the JIT** (`beacon-ion-0001`, `0003`).
  The board's U74 cores cannot read unaligned data in hardware. Each such
  read was emulated by the firmware and cost about 500-700 ns. The JIT now
  reads byte by byte where the data may be unaligned. Some common JavaScript
  operations got 4-20 times faster (see the table).
* **The JIT now uses the U74's Zba/Zbb instructions** on Haiku. Before, it
  only checked for them on Linux.
* On Beacon 0.6 the whole system also gets **faster memory copies** and a
  **1.5 GHz CPU** (it was 1.0 GHz). Netfarer benefits from both without
  shipping its own workaround.

### Video

* **Hardware H.264 decoding** on the StarFive JH7110 (Wave511), through a new
  FFmpeg decoder, `h264_wave511`, in the bundled `libavcodec`. If the Beacon
  driver or its firmware is missing, it falls back to software decoding by
  itself.
* **Video on the display's overlay plane, on by default.** With Beacon's
  `dc8200_overlay` driver (version 2, in Beacon 0.6), video frames go
  straight to the display controller's overlay plane, under the window,
  with a colour key. Netfarer no longer repaints the video area of the
  window for every frame: window updates during playback dropped from 27
  to 2 per second. To turn it off, set `NETFARER_VIDEO_OVERLAY=0`. Without
  the driver, Netfarer draws video in the window as before.
* **A new compositor and window drawing path for Haiku.** Local 720p video
  went from about 6 to 21 fps on the window path.
* YouTube is steered to H.264, the format the hardware decodes. AV1 and
  Media Source VP9 are off by default.

### Everything else

* **uBlock Origin 1.77.4 is bundled** (GPL v3, unmodified, signed by
  addons.mozilla.org) and is installed into each new profile. Heavy pages
  like YouTube become much lighter. Its button sits in the
  Extensions menu. You can remove it in *Add-ons and themes*.
* **No more crash on quit.**
* **Netfarer's icon in Deskbar** (new in 0.2-4). Deskbar shows a running
  application with the icon of the program that runs, which is the browser
  binary, not the launcher. Only the launchers had the icon, so Deskbar
  showed a generic one. The browser binaries (`netfarer/netfarer`,
  `netfarer-bin`) now carry the icon too.
* **Two looks.** *Modern* is the standard Firefox-style interface with
  Netfarer names (the default). *Retro* is a 1997-style interface (v2) with
  a big toolbar, Grok-made icons and the W globe: run `Netfarer --retro`,
  `netfarer-retro`, or Deskbar > Applications > Netfarer Retro. It has its
  own profile. Switching between them inside the browser is coming later.
* **New launcher.** Profiles and logs live in `~/config/settings/Netfarer`,
  so the app folder can be anywhere or read-only.
* **A Haiku package (`.hpkg`)** as well as the `.tar.xz`.
* New brand icons (`art/brand_v1`).
* Disk use is capped for small SD cards.

## How fast is it now

Measured on an Orange Pi RV (JH7110) under Beacon, December 4, 2026.

| What | Before | 0.2-4 |
|---|---|---|
| YouTube watch page, until fully loaded (1.5 GHz both) | 234-254 s | **about 45 s** (44.0-46.7 s) |
| Wikipedia | | 27-28 s |
| GitHub | | 31-33 s |
| BBC | | 34-36 s |
| Array-literal test (110,000 elements) | 29.7 s | 2.1 s |
| `s === "example"` string compare (1 GHz) | 560 ns | 50 ns |
| `obj[key]` with a non-atom key (1 GHz) | 840 ns | 170 ns |
| `DataView.getFloat64` at an odd offset (1 GHz) | 780 ns | 40 ns |
| Local 720p H.264 video, window path | about 6 fps | 21 fps |
| Window updates during overlay playback | 27 per second | 2 per second |

## Screenshots

Orange Pi RV, Beacon, December 4, 2026. Modern look:

![YouTube playing, modern look](docs/screenshots/0.2-4/netfarer-youtube.png)

Retro look:

![YouTube playing, retro look](docs/screenshots/0.2-4/netfarer-retro-youtube.png)

More, both looks: [docs/screenshots/0.2-4/](docs/screenshots/0.2-4/).

## What works, and what is still slow

* **Works:** browsing HTTPS sites, YouTube with hardware H.264 (Orange Pi
  RV), audio (AAC, Opus), the retro interface, and quitting cleanly.
* **YouTube:** the page loads in about 45 seconds, then the video plays. It
  can be choppy right after it starts, then keeps up. **Usable, and
  admittedly slow.** Faster page loads are the next goal.
* **Still slow:** big pages take about 30 seconds. The remaining time is
  spread over many parts of the browser, with no single bottleneck left.

## Tested on hardware vs not tested

Hardware: Orange Pi RV (StarFive JH7110) unless noted, Beacon test images
and Beacon 0.6 builds, HDMI display.

| What | Status |
|---|---|
| YouTube load about 45 s (0.2-2 build with the same libxul as 0.2-4), 19 stress loads without crashes | **Tested** |
| Wikipedia / GitHub / BBC load times | **Tested** |
| Video on the overlay plane (earlier overlay build) | **Tested**: right place and colours; video kept up after loading, choppy at times |
| Overlay v3 exactly as shipped | **Tested**: video watchable on all three boards with Beacon 0.6 |
| Wave511 hardware decode: every frame matches software decoding | **Tested** |
| uBlock Origin bundled, first-start pause measured (about 17-20 s) | **Tested** |
| uBlock Origin button in the Extensions menu (new in 0.2-3) | **Tested** (0.2-3 on the board: the button left the toolbar for the Extensions menu) |
| Installed as a system package on Beacon (0.2-2) | **Tested** |
| YouTube video on the VisionFive 2 and VisionFive 2 Lite (Beacon 0.6) | **Tested**: watchable on both |
| Deskbar icon for the running app (new in 0.2-4) | Not tested on the board yet (the icon attributes were checked in the package) |
| Other features on the VisionFive 2 and VisionFive 2 Lite | Not tested |
| Long video sessions | Needs the Wave511 memory fix in Beacon 0.6 (being tested) |

## Known issues

* **Pages load slowly** (YouTube about 45 s, other big sites about 30 s), and
  video can be choppy at times.
* **The first start of a new profile pauses for about 20 seconds** while
  uBlock Origin prepares its filter lists. Later starts don't pause.
* Hardware video and the overlay plane need Beacon's drivers on a JH7110
  board. Elsewhere, video is decoded in software and drawn in the window.
  VP9 and AV1 are never decoded in hardware (the Wave511 decodes only H.264
  and H.265), and H.265 is not wired up.
* On Beacon 0.5.2, hardware decoding could stop after hours with "Out of
  memory" until a reboot. Beacon 0.6 has the fix (being tested).
* `mmapfix.so` is still preloaded by the launcher, although libxul has the
  real fix, because every board test ran with it.
* The `.hpkg` install is read-only, so the retro interface runs CSS-only
  there: no Search/Security buttons, no status bar.
* Headless and screenshot modes do not work on Haiku.

## Coming next

* **More page-load speed.** We'll work through the remaining 45 seconds
  part by part. A likely next win is the **disk cache**. It is currently off,
  as a workaround from when the SD card was full, and turning it back on is
  being tested.
* Ship uBlock Origin's filter lists ready-made, so the first start doesn't
  pause.
* A switch between the retro and modern looks inside the browser.
* Tests on the VisionFive 2 and VisionFive 2 Lite.

## Install

On **Beacon 0.6** Netfarer is already installed: open it from Deskbar >
Applications > Netfarer, or click any web link.

Other Haiku-family riscv64 systems need `gcc_syslibs` and about 300 MB
free.

**Option A: `.tar.xz` (any folder)**

```
mkdir -p /boot/home/config/non-packaged/apps
tar -xJf netfarer-0.2-riscv64.tar.xz -C /boot/home/config/non-packaged/apps
/boot/home/config/non-packaged/apps/Netfarer/Netfarer
```

**Option B: Haiku package**

```
cp netfarer-0.2-4-riscv64.hpkg /boot/home/config/packages/
```

Then open Deskbar > Applications > Netfarer, or type `netfarer` in
Terminal. Profiles and logs are in `~/config/settings/Netfarer/`; please
attach `netfarer.log` to bug reports.

## Downloads

| File | SHA-256 |
|---|---|
| [`netfarer-0.2-4-riscv64.hpkg`](https://github.com/spacemonkeyboom/Webscape-Netfarer/releases/download/netfarer-0.2-4/netfarer-0.2-4-riscv64.hpkg) (Haiku package, 126 MiB) | `965377813c9368b4b808681c649da8aa58599dc646ac9668c7a511dd00057216` |
| [`netfarer-0.2-riscv64.tar.xz`](https://github.com/spacemonkeyboom/Webscape-Netfarer/releases/download/netfarer-0.2-4/netfarer-0.2-riscv64.tar.xz) (same browser as a folder, 95 MiB) | `341bb2cf492ace55cac52ea0064988b70e89d2f6fcb955297f973211a0bee510` |
| [`netfarer-0.2-riscv64-sources.tar.xz`](https://github.com/spacemonkeyboom/Webscape-Netfarer/releases/download/netfarer-0.2-4/netfarer-0.2-riscv64-sources.tar.xz) (our patches, FFmpeg changes, release scripts and licence texts) | `17585d2652eaabd81dbf9c99a440ba7cc971b2b49e4205bad23fef7859289ecb` |

All three are on the release page
[netfarer-0.2-4](https://github.com/spacemonkeyboom/Webscape-Netfarer/releases/tag/netfarer-0.2-4),
with a `SHA256SUMS` file.

## Environment switches

| Variable | Effect |
|---|---|
| `NETFARER_VIDEO_OVERLAY=0` | Draw video in the window instead of on the overlay plane |
| `BEACON_WAVE511=0` | Force software H.264 |
| `NETFARER_COMPOSITOR=` (empty) | Use the stock Firefox compositor |
| `NETFARER_PRESENT_ONECOPY=` (empty) | Use the old two-copy window drawing |
| `NETFARER_COMPOSITOR_STATS=1` | Print compositor frame timings to the log |
| `NF_NOJS=1` | Retro interface without its JS layer |

## Source, credits and licences

* Firefox changes (MPL 2.0): `firefox/patches/`, in the order given in
  `firefox/PATCHES.md`. New since 2026-11-30: `beacon-present-0001/0002`
  (compositor, window drawing), `beacon-perf-0001` to `0003`,
  `beacon-ion-0001` to `0004` (JIT fixes), and
  `beacon-overlay-0002-netfarer-video-overlay-v3`. The release's
  `source/` folder and the sources archive hold the same patches.
* FFmpeg `h264_wave511` (LGPL v3): `ffmpeg/`.
* uBlock Origin 1.77.4: Raymond Hill and contributors, GPL v3, shipped
  unmodified. Source: https://github.com/gorhill/uBlock/tree/1.77.4. Notice:
  `legal/UBLOCK-ORIGIN.txt`.
* Our own code, scripts and artwork: MIT. The artwork is AI-generated with
  Grok (xAI).
* Not included: the proprietary Wave511 firmware (Beacon ships it as its own
  package).
* Firefox and the Firefox logo are trademarks of the Mozilla Foundation and
  are not used here.
