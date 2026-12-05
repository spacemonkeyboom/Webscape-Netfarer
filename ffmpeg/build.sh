#!/bin/sh
# SPDX-License-Identifier: MIT
# Beacon (v3, ioctl v7 with v6 fallback): cross-build FFmpeg 4.3 libavcodec.so.58 with h264_wave511 for
# Haiku riscv64. Same configure options as the HaikuPorts ffmpeg-4.3-2
# riscv64 package (read from its libavcodec), minus OpenSSL, iconv, lzma (not NEEDED by the original libavcodec; OpenSSL is libavformat
# only; not shipped) plus --disable-programs/--disable-doc.
# Usage: build.sh <new build dir>
set -e
B=$1; [ -z "$B" ] && { echo "usage: build.sh <new build dir>"; exit 1; }
[ -e "$B" ] && { echo "exists: $B (use a _v2 dir)"; exit 1; }
mkdir -p "$B"; B=$(realpath "$B")
W=$(cd "$(dirname "$0")/.." && pwd)
SYSROOT=$HOME/beacon/qt5/sysroot
export PATH=$HOME/beacon/haiku/generated.riscv64/cross-tools-riscv64/bin:$PATH
H=$SYSROOT/boot/system/develop/headers
cd "$B"
$W/src/ffmpeg-4.3/configure \
	--enable-cross-compile --cross-prefix=riscv64-unknown-haiku- \
	--target-os=haiku --arch=riscv64 --sysroot=$SYSROOT \
	--extra-cflags="-I$H/os -I$H/os/drivers -I$H/os/support -I$H/os/kernel" \
	--prefix=/packages/ffmpeg-4.3-2/.self --libdir=/packages/ffmpeg-4.3-2/.self/lib \
	--shlibdir=/packages/ffmpeg-4.3-2/.self/lib \
	--disable-debug --disable-stripping --disable-static --enable-shared \
	--enable-version3 --disable-openssl --disable-iconv --disable-lzma --disable-programs --disable-doc \
	> configure.out 2>&1 || { tail -30 configure.out; exit 1; }
grep -E 'h264_wave511|^CONFIG_WAVE511|^CONFIG_H264_WAVE511' config.h ffbuild/config.mak libavcodec/codec_list.c || true
make -j2 libavcodec/libavcodec.so.58 > make.out 2>&1 || { tail -40 make.out; exit 1; }
ls -la libavcodec/libavcodec.so*
