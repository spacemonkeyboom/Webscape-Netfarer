# Webscape Netfarer 0.5 for Beacon / Haiku riscv64 (December 2026)

Tag: `netfarer-0.5`. The previous published release was `netfarer-0.2-4`.
The builds 0.2-5 to 0.2-10 in between were not published here (Beacon 0.7
ships 0.2-7), so their changes are included below. 0.5 is the 0.2-10 browser
with a new version number: no code changes since 0.2-10.

Webscape Netfarer is a web browser based on Mozilla Firefox 160.0.1, built for
[Beacon](https://github.com/spacemonkeyboom/Beacon-OS) and other Haiku-family
systems on riscv64. Based on Mozilla Firefox; not affiliated with or endorsed
by Mozilla. Not affiliated with Netscape. Mozilla requires a modified Firefox
to be rebranded, so this browser is called Webscape Netfarer and uses no
Firefox name or logo. We hope other projects can make use of our code.

**Netfarer 0.5 will ship in Beacon 0.7.1** as its default browser. For other
Haiku-family riscv64 systems, see the downloads below.

![Netfarer 0.5 with the retro interface playing YouTube on a Milk-V Jupiter running Beacon](docs/screenshots/netfarer-0.5-jupiter-youtube.png)

*Netfarer 0.5 playing YouTube on a Milk-V Jupiter (SpacemiT K1) running Beacon.*

## In short

* **Page loading is slow. While a page is still loading, video stutters.
  Once loading finishes, video is smooth on all five boards**: Orange Pi
  RV, VisionFive 2, VisionFive 2 Lite, Orange Pi RV2 and Milk-V Jupiter
  (tested by the user, December 14, 2026).
* **Hardware video on the SpacemiT K1.** H.264 is now decoded by the K1's
  video engine (Linlon VPU) and shown on the display's hardware video
  layer, on the Orange Pi RV2 and the Milk-V Jupiter. On the Jupiter,
  YouTube played over Wi-Fi, with sound.
* **Boards**: the JH7110 boards (VisionFive 2, VisionFive 2 Lite, Orange Pi
  RV) and the SpacemiT K1 boards (Orange Pi RV2, Milk-V Jupiter), all with
  hardware H.264 and the video layer.
* **WebGL 1 on the GPU**, through OpenGL ES 2.0 and EGL.
* **A lighter first launch**: on a fresh profile YouTube's full page loads
  in about 48 s instead of 60 s.
* Pages are **still slow** on these boards (about 45 s and more for big
  pages). See Known limits.

## What's new since 0.2-4

### Video

* **Hardware H.264 on the SpacemiT K1** (0.2-9). The bundled `libavcodec`
  has a new decoder, `h264_linlon`, for the K1's Arm China Linlon VPU
  through Beacon's `linlon_k1` driver. It is picked by itself when the
  device `/dev/video/linlon/1` exists; on the JH7110 nothing changes (the
  Wave511 decoder is used as before). Without the driver, or if the VPU
  reports an error, it falls back to software decoding in the same process.
  Measured on an Orange Pi RV2 through Netfarer's own libraries: 720p
  H.264 at 183 fps and 1080p at 92.7 fps, output bit-exact with software.
  During YouTube playback the busiest Netfarer thread used about 5-9% CPU.
  `BEACON_LINLON=0` turns it off.
* **One video-layer device for both SoCs** (0.2-8, patch
  `beacon-overlay-0003`). Netfarer now opens Beacon's generic
  `/dev/misc/video_overlay`, which `dc8200_overlay` publishes on the JH7110
  and `saturn_overlay` on the K1, and falls back to the old
  `/dev/misc/dc8200_overlay` name on older JH7110 images. It reads the
  driver's size and scaling limits. On by default;
  `NETFARER_VIDEO_OVERLAY=0` draws video in the window instead.

### Graphics

* **WebGL 1 on the GPU** (0.2-6). Zink on the boards' PowerVR GPUs offers
  OpenGL 2.1, too old for Firefox's desktop-GL WebGL, so Netfarer makes its
  WebGL contexts as OpenGL ES 2.0 through EGL (`MOZ_WEBGL_FORCE_EGL` in
  `netfarer.env`, pref `gfx.egl.prefer-gles.enabled`). On the JH7110 boards
  with Beacon 0.7: about 47-55 fps on the WebGL 1 test page, get.webgl.org
  shows its cube, 60 live contexts work. Needs Beacon's Mesa 26.2.8-110 or
  later (the package requires it). `NETFARER_WEBGL_GLES=0` turns it off.

### Speed

* **Lighter first launch** (0.2-7). A new profile used to spend minutes of
  CPU time and SD-card writes on background work before pages could load.
  Now off by default: studies and experiments, ML and AI features, search
  telemetry categorization, Firefox Suggest data, scheduled backups,
  system add-on updates, the new-tab feeds and onboarding
  (`netfarer-beacon.js` and `distribution/policies.json`; the policies are
  not locked, so you can turn things back on). uBlock Origin no longer holds
  every request until its filter lists are compiled. Security data (OneCRL,
  CRLite, intermediate certificates) stays on. Fresh profile, YouTube full
  page: **about 60 → 48 s** (Orange Pi RV).

### Everything else

* **Deskbar shows "Netfarer"** for the running browser (0.2-5): the browser
  binary is now `netfarer/Netfarer`.
* **The icons and app signatures are back** (0.2-10). 0.2-9 had been
  repacked in a way that dropped them (Deskbar showed no Netfarer icons,
  and Haiku could not make Netfarer the preferred app for web links). The
  package now carries all ten of them again. How to keep them:
  [tools/release/ATTRIBUTES.md](tools/release/ATTRIBUTES.md).

### Source

* New patches: `firefox/patches/beacon-overlay-0003-netfarer-video-overlay-generic.patch`,
  `ffmpeg/ffmpeg-4.3-wave511_v3-linlon_v1.patch` (with `ffmpeg/build_v4.sh`).
* Published now: `firefox/patches/beacon-firefox-0002-haiku-cpuid-x86-only.patch`
  (in every build so far, but missing from the earlier source folders).
* Corrected: `beacon-firefox-160.0.1-riscv64.patch` and
  `beacon-overlay-0002-netfarer-video-overlay-v3.patch` had broken hunks
  that did not apply (see `firefox/PATCHES.md`). The code is unchanged.
* The package's `source/` folder, the sources download and this repository
  hold the same patches.
* Checked: the Firefox 160.0.1 and FFmpeg 4.3 tarballs plus the published
  patches, in the documented order, give exactly the trees that the shipped
  `libxul.so` and `libavcodec.so.58` were built from.

## Screenshots

Milk-V Jupiter (SpacemiT K1), Beacon 0.7.1 test build, retro look, December
14, 2026:

![Netfarer 0.5 with the retro interface playing a YouTube music video on a Milk-V Jupiter running Beacon](docs/screenshots/netfarer-0.5-jupiter-youtube-2.png)

*Netfarer 0.5 playing a YouTube video on a Milk-V Jupiter (SpacemiT K1) running Beacon.*

Earlier screenshots (Orange Pi RV, both looks): [docs/screenshots/0.2-4/](docs/screenshots/0.2-4/).

## Tested on hardware vs not tested

Beacon test images (0.7.1 test builds) and the Beacon 0.7 release, HDMI
displays. "0.2-x" says which build was tested; 0.5 has the same browser
files as 0.2-10, and 0.2-10 the same as 0.2-9 apart from the attributes.

| What | Status |
|---|---|
| YouTube, hardware H.264 (Linlon) + video layer, Orange Pi RV2 (0.2-9) | **Tested**: smooth; busiest thread about 5-9% CPU |
| YouTube over Wi-Fi with sound, Milk-V Jupiter (0.2-9) | **Tested** December 14 |
| `h264_linlon` output bit-exact with software, 720p 183 fps / 1080p 92.7 fps (RV2) | **Tested** |
| YouTube, hardware H.264 (Wave511) + video layer, VisionFive 2, VisionFive 2 Lite, Orange Pi RV | **Tested**: smooth (0.2-7 in Beacon 0.7 on all three) |
| Video smooth after the page has loaded, stutters while loading: Orange Pi RV, VisionFive 2, VisionFive 2 Lite, Orange Pi RV2, Milk-V Jupiter | **Tested** by the user, December 14 |
| WebGL 1 on the GPU, get.webgl.org, all three JH7110 boards (0.2-7, Beacon 0.7) | **Tested** |
| YouTube with sound, all three JH7110 boards (0.2-7, Beacon 0.7) | **Tested** |
| Fresh-profile first launch 60 → 48 s (0.2-7, Orange Pi RV) | **Tested** |
| Ten icon / app-signature attributes in the package | **Checked in the package** (`package list -a`) |
| Deskbar icons on the board with 0.5 / 0.2-10 | Not confirmed yet |
| WebGL on the SpacemiT K1 boards | Not tested |
| The `.tar.xz` install on the K1 boards | Not tested |
| Long video sessions on the K1 boards | Not tested |

## Known limits

* **Video stutters while a page is still loading.** Once loading finishes,
  video is smooth on all five boards.
* **Pages load slowly**: about 45 s and more for big pages. YouTube's own
  JavaScript needs about 36-42 s on a JH7110 even with a warm profile. The
  first launch right after boot is slower still (Netfarer is read from the
  SD card: about 60 s to a usable YouTube page, 78 s to the full page, on
  an Orange Pi RV).
* **The first video on the K1 can be jerky.** In one early session, YouTube
  ads were hardware-decoded but looked jerky; not reproduced since.
* **Once, a Netfarer started right after a force-quit fell back to software
  decoding on the K1** (the VPU opened but gave no frames). The next
  restarts were fine. The fallback reason is not logged yet.
* **No WebGL 2** (needs OpenGL ES 3) and **no antialiasing** in WebGL.
* VP9 and AV1 are not hardware decoded; AV1 and Media Source VP9 are off by
  default so YouTube serves H.264. H.265 is not wired up in Netfarer.
* Hardware video needs Beacon's drivers (and, on the JH7110, the Wave511
  firmware, which is not included). Elsewhere, video is decoded in software
  and drawn in the window.
* Screenshots taken with Haiku's `screenshot` do not show video on the
  hardware video layer (dark rectangle).
* The `.hpkg` install is read-only, so the retro interface runs CSS-only
  there: no Search/Security buttons, no status bar. The retro files in the
  package are the stage 1 set (`firefox/retro/stage1/`); retro v2 is not
  packaged yet.
* `mmapfix.so` is still preloaded by the launcher, although libxul has the
  real fix.
* Headless and screenshot modes of Firefox do not work on Haiku.
* Cosmetic: the bundled `libavcodec` embeds its configure line, which
  contains a build-machine path. It will be cleaned up at the next FFmpeg
  rebuild.

## Install

On **Beacon 0.7.1** (when released) Netfarer 0.5 is already installed: open
it from Deskbar > Applications > Netfarer, or click any web link.

Other Haiku-family riscv64 systems need `gcc_syslibs`, Mesa 26.2.8-110 or
later for WebGL (the `.hpkg` requires it), and about 300 MB free.

**Option A: `.tar.xz` (any folder)**

```
mkdir -p /boot/home/config/non-packaged/apps
tar -xJf netfarer-0.5-riscv64.tar.xz -C /boot/home/config/non-packaged/apps
/boot/home/config/non-packaged/apps/Netfarer/Netfarer
```

The `.tar.xz` has no Haiku icons; the `.hpkg` does.

**Option B: Haiku package**

```
cp netfarer-0.5-1-riscv64.hpkg /boot/home/config/packages/
```

Then open Deskbar > Applications > Netfarer, or type `netfarer` in
Terminal. Profiles and logs are in `~/config/settings/Netfarer/`; please
attach `netfarer.log` to bug reports.

## Downloads

| File | SHA-256 |
|---|---|
| [`netfarer-0.5-1-riscv64.hpkg`](https://github.com/spacemonkeyboom/Webscape-Netfarer/releases/download/netfarer-0.5/netfarer-0.5-1-riscv64.hpkg) (Haiku package, 125 MiB) | `baa9963e4c6dc699f2c74707a45eb7ac1951b06ba8b50ec505a9f8d2cb744b35` |
| [`netfarer-0.5-riscv64.tar.xz`](https://github.com/spacemonkeyboom/Webscape-Netfarer/releases/download/netfarer-0.5/netfarer-0.5-riscv64.tar.xz) (same browser as a folder, 95 MiB) | `406522e70714b8406a94b559c23b720c38ac9656505c567b49610977666669f3` |
| [`netfarer-0.5-riscv64-sources.tar.xz`](https://github.com/spacemonkeyboom/Webscape-Netfarer/releases/download/netfarer-0.5/netfarer-0.5-riscv64-sources.tar.xz) (our Firefox and FFmpeg patches, build scripts, release scripts and licence texts) | `14bd334d868bda09d9cec1b04133d9d32f91f8dbd510e2d7267bfa3e0e73eb85` |

All three are on the release page
[netfarer-0.5](https://github.com/spacemonkeyboom/Webscape-Netfarer/releases/tag/netfarer-0.5),
with a `SHA256SUMS` file.

## Environment switches

| Variable | Effect |
|---|---|
| `NETFARER_VIDEO_OVERLAY=0` | Draw video in the window instead of on the hardware video layer |
| `BEACON_WAVE511=0` | Force software H.264 (JH7110) |
| `BEACON_LINLON=0` | Do not use the K1 Linlon decoder |
| `NETFARER_WEBGL_GLES=0` | WebGL through desktop GL instead of OpenGL ES/EGL |
| `NETFARER_COMPOSITOR=` (empty) | Use the stock Firefox compositor |
| `NETFARER_PRESENT_ONECOPY=` (empty) | Use the old two-copy window drawing |
| `NETFARER_COMPOSITOR_STATS=1` | Print compositor frame timings to the log |
| `NF_NOJS=1` | Retro interface without its JS layer |

## Source and licences

* Firefox changes (MPL 2.0): `firefox/patches/`, in the order given in
  `firefox/PATCHES.md`, on top of Firefox 160.0.1 and the HaikuPorts
  patchsets named in `firefox/PROVENANCE.md`. The sources download has
  the same patches plus the build notes and mozconfigs.
* FFmpeg `h264_wave511` and `*_linlon` (LGPL v3 as built): `ffmpeg/`. The
  driver ioctl headers in the patches are MIT.
* uBlock Origin 1.77.4: Raymond Hill and contributors, GPL v3, shipped
  unmodified. Source: https://github.com/gorhill/uBlock/tree/1.77.4. Notice:
  `legal/UBLOCK-ORIGIN.txt`.
* Our own code, scripts and artwork: MIT. The artwork is AI-generated with
  Grok (xAI).
* Not included: the proprietary Wave511 firmware, and the K1 VPU firmware
  (Beacon ships them with its drivers).
* Firefox and the Firefox logo are trademarks of the Mozilla Foundation and
  are not used here. Based on Mozilla Firefox; not affiliated with or
  endorsed by Mozilla. Not affiliated with Netscape.
