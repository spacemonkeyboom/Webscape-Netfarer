Webscape Netfarer @VERSION@ for Beacon / Haiku riscv64
=========================================

A web browser based on Mozilla Firefox 160.0.1, built for Beacon (a
Haiku-compatible OS) on riscv64 boards. Based on Mozilla Firefox; not
affiliated with or endorsed by Mozilla.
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
Needs about 300 MB free on the target volume.
Optional icon on the launcher (Haiku): resattr -O -o Netfarer icons/netfarer-icon.rsrc

Hardware video
--------------
H.264 is decoded by the StarFive JH7110 Wave511 block when the Beacon
wave511_jh7110 driver is present (/dev/video/wave511/0) and its firmware is at
/boot/home/chagall.bin (not included). Otherwise libavcodec decodes in
software. VP9 and AV1 are not hardware decoded; AV1 and Media Source VP9 are
off by default (netfarer/defaults/pref/netfarer-beacon.js) so YouTube serves H.264.

JavaScript speed (0.2-2)
------------------------
The riscv64 JIT no longer builds quadratic branch chains for shared labels
(source/firefox-patches/beacon-ion-0004-*): YouTube's watch page loads in
about 45 s on a 1.5 GHz JH7110 instead of about 4 minutes. beacon-ion-0003
stops the JIT from making misaligned loads, which the U74 core emulates in
firmware. Video goes to the DC8200 overlay plane when the dc8200_overlay
driver (version 2) is present.

Environment switches
--------------------
  BEACON_WAVE511=0            force software H.264
  NETFARER_COMPOSITOR=        (empty) use the stock Firefox compositor
  NETFARER_PRESENT_ONECOPY=   (empty) use the two-copy window present
  NETFARER_COMPOSITOR_STATS=1 print compositor frame stats to the log
  NETFARER_VIDEO_OVERLAY=0    draw video in the window instead of the overlay plane
  NF_NOJS=1                   retro interface without its JS layer
libxul in this bundle: @XUL@

Licences: legal/NOTICE.txt. Corresponding source for our changes: source/.
