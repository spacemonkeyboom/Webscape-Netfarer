# FFmpeg 4.3 with the Beacon `h264_wave511` decoder

This is the corresponding source for `lib/libavcodec.so.58` in the Netfarer
riscv64 release bundles (from Netfarer 0.2). FFmpeg is licensed under the GNU
LGPL; this build uses `--enable-version3`, so the library is **LGPL v3**.

| File | What |
|---|---|
| `ffmpeg-4.3-wave511_v3.patch` | The complete change against pristine FFmpeg 4.3 (`patch -p1`): `configure`, `libavcodec/allcodecs.c`, `libavcodec/Makefile`, and the new `libavcodec/wave511dec.c` (LGPL 2.1+, like FFmpeg) and `libavcodec/wave511_ioctl.h` (MIT, the driver's ioctl contract). Checked: applying it to the tarball gives exactly the tree that was built. |
| `build.sh` | The cross-build used (Haiku riscv64 cross tools, configure options of the HaikuPorts `ffmpeg-4.3-2` riscv64 package minus OpenSSL/iconv/lzma, plus `--disable-programs --disable-doc`). |
| `w511_avtest.c`, `build_avtest.sh`, `board_avtest.sh` | Test program and board script: decodes an MP4's H.264 track the way Firefox does and compares hardware and software frame checksums. |

Upstream source: <https://ffmpeg.org/releases/ffmpeg-4.3.tar.xz>,
sha256 `1d0ad06484f44bcb97eba5e93c40bcb893890f9f64aeb43e46cd9bb4cbd6795d`.

Exact configure line (also embedded in the library):

```
--enable-cross-compile --cross-prefix=riscv64-unknown-haiku- --target-os=haiku --arch=riscv64
--sysroot=<Haiku riscv64 sysroot> --extra-cflags='-I<sysroot>/boot/system/develop/headers/os
-I.../os/drivers -I.../os/support -I.../os/kernel' --prefix=/packages/ffmpeg-4.3-2/.self
--libdir=/packages/ffmpeg-4.3-2/.self/lib --shlibdir=/packages/ffmpeg-4.3-2/.self/lib
--disable-debug --disable-stripping --disable-static --enable-shared --enable-version3
--disable-openssl --disable-iconv --disable-lzma --disable-programs --disable-doc
```

## How the decoder works

`h264_wave511` is registered ahead of FFmpeg's software `h264`, so Firefox's
`avcodec_find_decoder(AV_CODEC_ID_H264)` gets it. It opens
`/dev/video/wave511/<n>` (Beacon's `wave511_jh7110` kernel driver, ioctl
interface v7 with v6 fallback), asks the driver to load the firmware
(`/boot/home/chagall.bin`, not distributed), and streams Annex-B packets to the
VPU. If the device or firmware is missing, or the firmware reports an error,
it falls back in-process to the software H.264 decoder, so the library is a
drop-in replacement for the stock `libavcodec.so.58`. `BEACON_WAVE511=0`
forces software; `BEACON_WAVE511=/dev/video/wave511/1` picks a node.

Board results (Orange Pi RV, 2026-12-04, from `board_avtest.sh`): hardware and
software frame sums match; 1080p about 118 fps and 720p about 142 fps decode
with frames copied straight into FFmpeg's buffers; seek OK; `BEACON_WAVE511=0` OK.
