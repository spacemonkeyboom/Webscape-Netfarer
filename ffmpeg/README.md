# FFmpeg 4.3 with the Beacon `h264_wave511` and `*_linlon` decoders

This is the corresponding source for `lib/libavcodec.so.58` in the Netfarer
riscv64 release bundles (from Netfarer 0.2). FFmpeg is licensed under the GNU
LGPL; this build uses `--enable-version3`, so the library is **LGPL v3**.

**Netfarer 0.5** (and 0.2-9, 0.2-10) ships the `ffmpeg-wave511_v4` build:
pristine FFmpeg 4.3 + `ffmpeg-4.3-wave511_v3.patch` (`patch -p1`) +
`ffmpeg-4.3-wave511_v3-linlon_v1.patch` (`patch -p3`, on top of the first),
built with `build_v4.sh`. The library in 0.5 has sha256
`25907ae5042f0dd0509a99ce437e00cfec19031c2c061549389d1e2ff684e823`. Checked on
2026-12-14: applying the two patches to the 4.3 tarball gives exactly the tree
that was built. Netfarer 0.2 to 0.2-8 shipped the v3 build (first patch only,
`build.sh`).

| File | What |
|---|---|
| `ffmpeg-4.3-wave511_v3.patch` | The complete change against pristine FFmpeg 4.3 (`patch -p1`): `configure`, `libavcodec/allcodecs.c`, `libavcodec/Makefile`, and the new `libavcodec/wave511dec.c` (LGPL 2.1+, like FFmpeg) and `libavcodec/wave511_ioctl.h` (MIT, the driver's ioctl contract). Checked: applying it to the tarball gives exactly the tree that was built. |
| `ffmpeg-4.3-wave511_v3-linlon_v1.patch` | Netfarer 0.5: the change from the v3 tree to the v4 tree (`patch -p3` after the v3 patch; paths start with `ffmpeg-wave511_v4/src/ffmpeg-4.3/`): `configure`, `libavcodec/allcodecs.c`, `libavcodec/Makefile`, `libavcodec/wave511dec.c` (software fallback picks `h264_linlon` on the K1), and the new `libavcodec/linlondec.c` (LGPL 2.1+, like FFmpeg) and `libavcodec/linlon_ioctl.h` (MIT, the `linlon_k1` driver's ioctl contract). No vendor (Arm China / SpacemiT) code and no Linux driver code. |
| `build_v4.sh` | The build used for the v4 library. Same as `build.sh` except `make -j4` (its header comment still says v3). |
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

## SpacemiT K1: `h264_linlon` (Netfarer 0.5)

On the SpacemiT K1 (Orange Pi RV2, Milk-V Jupiter) there is no Wave511 node.
`h264_wave511`'s software fallback then opens `h264_linlon` instead of the
plain software `h264` decoder when `/dev/video/linlon/1` exists (Beacon's
`linlon_k1` driver). `h264_linlon` streams to the K1's Arm China Linlon VPU and
has its own in-process software fallback, like `h264_wave511`. On the JH7110
nothing changes. `BEACON_LINLON=0` forces software; `BEACON_LINLON=/path`
picks the node. The library also has `hevc_linlon` and `vp9_linlon`.

Board result (Orange Pi RV2, 2026-12-09, through Netfarer's own libraries):
720p 183 fps and 1080p 92.7 fps H.264, output bit-exact with software.

Board results (Orange Pi RV, 2026-12-04, from `board_avtest.sh`): hardware and
software frame sums match; 1080p about 118 fps and 720p about 142 fps decode
with frames copied straight into FFmpeg's buffers; seek OK; `BEACON_WAVE511=0` OK.
