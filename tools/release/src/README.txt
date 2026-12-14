Webscape Netfarer @VERSION@ for Beacon / Haiku riscv64
================================================

A web browser based on Mozilla Firefox 160.0.1, built for Beacon (a
Haiku-compatible OS) on riscv64 boards. Based on Mozilla Firefox; not
affiliated with or endorsed by Mozilla. Not affiliated with Netscape.
Release notes, TESTED / NOT TESTED list: RELEASE-NOTES-@VERSION@.md in
https://github.com/spacemonkeyboom/Webscape-Netfarer (tag @TAG@).

Run
---
  ./Netfarer [url]          modern interface (stock Firefox UI, Netfarer names)
  ./Netfarer --retro [url]  retro 1997-style interface (opt-in, own profile)
  ./netfarer-retro [url]    same as --retro

Profiles and logs: ~/config/settings/Netfarer/ (profile/, retro-profile/,
netfarer.log, retro.log). The app folder itself can be read-only.

Install (from the .tar.xz)
--------------------------
  mkdir -p /boot/home/config/non-packaged/apps
  tar -xJf netfarer-@VERSION@-riscv64.tar.xz -C /boot/home/config/non-packaged/apps
  /boot/home/config/non-packaged/apps/Netfarer/Netfarer
Needs about 300 MB free on the target volume. The .tar.xz has no Haiku
attributes; the .hpkg has the icons and app
signatures. Optional icon on the launcher (Haiku):
  resattr -O -o Netfarer icons/netfarer-icon.rsrc
WebGL needs mesa >= 26.2.8-110 (Beacon 0.7 and later).

Hardware video
--------------
H.264 is decoded in hardware when the Beacon driver and its firmware are
present, by the bundled lib/libavcodec.so.58 (FFmpeg 4.3 + Beacon decoders):
  - StarFive JH7110 (VisionFive 2, VisionFive 2 Lite, Orange Pi RV): Wave511,
    driver wave511_jh7110 (/dev/video/wave511/0), firmware chagall.bin (not
    included in this release).
  - SpacemiT K1 (Orange Pi RV2, Milk-V Jupiter): Linlon VPU, driver
    linlon_k1 (/dev/video/linlon/1), decoder h264_linlon.
Otherwise libavcodec decodes in software. VP9 and AV1 are not hardware decoded;
AV1 and Media Source VP9 are off by default (netfarer/defaults/pref/
netfarer-beacon.js) so YouTube serves H.264.

Video is shown on the hardware video layer (/dev/misc/video_overlay, published
by Beacon's dc8200_overlay driver on the JH7110 and saturn_overlay on the K1;
older JH7110 images: /dev/misc/dc8200_overlay). Without it, video is drawn in
the window.

JavaScript speed
----------------
The riscv64 JIT no longer builds quadratic branch chains for shared labels
(source/firefox-patches/beacon-ion-0004-*): YouTube's watch page loads in
about 45 s on a 1.5 GHz JH7110 instead of about 4 minutes. beacon-ion-0003
stops the JIT from making misaligned loads, which the U74 core emulates in
firmware. A new profile skips Mozilla background work (studies, ML/AI
features, Suggest data, scheduled backups; netfarer-beacon.js and
distribution/policies.json), so the first launch is lighter.

Environment switches
--------------------
  BEACON_WAVE511=0            force software H.264 (JH7110)
  BEACON_LINLON=0             do not use the K1 Linlon decoder
  NETFARER_COMPOSITOR=        (empty) use the stock Firefox compositor
  NETFARER_PRESENT_ONECOPY=   (empty) use the two-copy window present
  NETFARER_COMPOSITOR_STATS=1 print compositor frame stats to the log
  NETFARER_VIDEO_OVERLAY=0    draw video in the window instead of the video layer
  NETFARER_WEBGL_GLES=0       WebGL through desktop GL instead of GLES/EGL
  NF_NOJS=1                   retro interface without its JS layer
libxul in this bundle: @XUL@
libavcodec in this bundle: FFmpeg 4.3 + ffmpeg-4.3-wave511_v3.patch (patch -p1)
+ ffmpeg-4.3-wave511_v3-linlon_v1.patch (patch -p3), built with
source/ffmpeg/build_v4.sh.

Licences: legal/NOTICE.txt. Corresponding source for our changes: source/,
and the netfarer-@VERSION@-riscv64-sources.tar.xz download.
