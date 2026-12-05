#!/bin/sh
# SPDX-License-Identifier: LGPL-2.1-or-later
# Cross-compile w511_avtest for Haiku riscv64 against the FFmpeg 4.3 headers
# of the HaikuPorts ffmpeg_devel package and the bundle's libraries
# (libavcodec from build/ when present, else the stock one).
# Usage: build_avtest.sh [output]   (default: ../build-avtest/w511_avtest)
set -e
W=$(cd "$(dirname "$0")/.." && pwd)
OUT=${1:-$W/build-avtest/w511_avtest}
mkdir -p "$(dirname "$OUT")"
SYSROOT=$HOME/beacon/qt5/sysroot
export PATH=$HOME/beacon/haiku/generated.riscv64/cross-tools-riscv64/bin:$PATH
L=$W/hpkg/ffmpeg/lib
AVC=$W/build/libavcodec/libavcodec.so.58
[ -f "$AVC" ] || AVC=$L/libavcodec.so.58
riscv64-unknown-haiku-gcc --sysroot=$SYSROOT -O2 -Wall -Wextra \
	-Wno-unused-parameter -Wno-deprecated-declarations \
	-I$W/hpkg/ffmpeg_devel/develop/headers \
	-o "$OUT" "$W/tools/w511_avtest.c" \
	$L/libavformat.so.58 "$AVC" $L/libavutil.so.56 \
	-Wl,-rpath-link,$L -Wl,--allow-shlib-undefined
echo "built $OUT"
