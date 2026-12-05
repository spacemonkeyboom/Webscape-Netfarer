#!/bin/sh
# SPDX-License-Identifier: LGPL-2.1-or-later
# Run on the board (Haiku riscv64). Expects /boot/home/w511v3/ to hold
# w511_avtest and the rebuilt libavcodec.so.58; the bundle stays untouched
# in /boot/home/nf (its own libavcodec is shadowed only for these runs).
D=/boot/home/nf
N=/boot/home/w511v3
V=/boot/home/vid2
export LIBRARY_PATH=$N:$D/lib:$D/netfarer:%A/lib:/boot/system/lib
T=$N/w511_avtest
run() { echo "=== $*"; $T "$@" 2>&1; echo "exit $?"; }
run /boot/home/h264.mp4
run --sw /boot/home/h264.mp4
run $V/h264-720p-high.mp4
run --sw $V/h264-720p-high.mp4
run $V/h264-1080p-baseline.mp4
run $V/h264-1080p-clean10.mp4
run --seek-at 60 $V/h264-720p-big.mp4
echo "=== BEACON_WAVE511=0"; BEACON_WAVE511=0 $T --frames 30 $V/h264-720p-high.mp4 2>&1
grep -a -E 'stream:' /boot/system/var/log/syslog | tail -20
