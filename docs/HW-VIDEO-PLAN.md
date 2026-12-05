# Netfarer hardware H.264 plan (Wave511, no Firefox rebuild)

Date: 2026-12-03 (v2 section 2026-12-04). Status: decoder ported to the real ioctl v6 streaming API and rebuilt (see "v2: ported to ioctl v6"). Nothing here has run on a board.

Short version: replace only `lib/libavcodec.so.58` in the Netfarer bundle with a rebuild of the same FFmpeg 4.3 that adds one decoder, `h264_wave511`. Firefox picks it without code changes. The decoder sends H.264 to `/dev/video/wave511/<n>`. If the device is missing, busy, or fails, it decodes inside the same library with FFmpeg's software `h264`. YouTube has to be told to send avc1 with two prefs (below). The WebM pref stays on.

## 1. Where the bundled FFmpeg comes from

- The five libraries in the release bundle (`netfarer-riscv64-2026-11-30.tar.gz`, `lib/`) are byte-identical to the HaikuPorts package `ffmpeg-4.3-2-riscv64.hpkg`. That package is already on this laptop: `~/beacon/haiku/generated.riscv64/download/ffmpeg-4.3-2-riscv64.hpkg`, with `ffmpeg_devel-4.3-2-riscv64.hpkg` beside it. `libavcodec.so.58.91.100` SHA-256 `6917d21d4f9aaa371f6d955900e476d7084aa2df4d35fb4898320a798f43b51b` is the same in the bundle, in `firefox/test/board-ffmpeg-libs/` and in the package.
- Package metadata: version 4.3-2, vendor Haiku Project, licence "GNU LGPL v3" (built with `--enable-version3`), source `https://ffmpeg.org/releases/ffmpeg-4.3.tar.xz`. It was built in 2021 with GCC 8.3.0 (`.comment`).
- Configure line, read from the string inside `libavcodec`: `--disable-debug --disable-stripping --disable-static --enable-shared --enable-version3 --enable-openssl` (plus the `/packages/ffmpeg-4.3-2/.self` paths). No external codec libraries are used. `libavcodec` NEEDS `libswresample.so.3`, `libavutil.so.56`, `libz.so.1` and `libroot.so`, with symbol version `LIBAVCODEC_58`.
- There is no `ffmpeg-4.3` recipe on this machine. `~/beacon/refs/RenkuOSPorts/media-video/ffmpeg/` has 4.2.9, 6.1.6 and 8.1.2 recipes only. The riscv64 build is a plain one, so the configure line above is all that is needed to reproduce it.
- Source used for the rebuild: `ffmpeg-4.3.tar.xz` from ffmpeg.org, SHA-256 `1d0ad06484f44bcb97eba5e93c40bcb893890f9f64aeb43e46cd9bb4cbd6795d`, in `~/beacon/local-build/ffmpeg-wave511_v1/src-dl/`.
- Toolchain: `~/beacon/haiku/generated.riscv64/cross-tools-riscv64/bin/riscv64-unknown-haiku-gcc` (GCC 13.3.0). Sysroot: `~/beacon/qt5/sysroot`, the one the Firefox library builds use (`firefox/notes/env.sh`).

Only `libavcodec.so.58` gets replaced. The original `libavutil`, `libswresample`, `libavformat` and `libswscale` stay. That works because the rebuild uses the same 4.3 source, so the private `avpriv_*` symbols match. OpenSSL is turned off for the rebuild. Only `libavformat` uses it, and the sysroot has OpenSSL 3, not 1.1.

## 2. How Firefox 160 picks and drives the decoder

Files: `dom/media/platforms/ffmpeg/FFmpegDataDecoder.cpp`, `FFmpegVideoDecoder.cpp/.h`, `FFmpegVideoUtils.h`, `FFmpegLibWrapper.cpp`.

- The Haiku build does not define `MOZ_USE_HWDECODE`. That needs `MOZ_ENABLE_VAAPI` or `MOZ_ENABLE_V4L2`, and `obj_v1/config.status` has neither. So the `h264_v4l2m2m` by-name path (`FFmpegVideoDecoder.cpp` around line 3382) and the `media.ffmpeg.*` hardware prefs never run here. The only path is `InitSWDecoder()` → `FindSoftwareAVCodec()`.
- `FindSoftwareAVCodec()` (libavcodec 58 and later) walks `av_codec_iterate()` in order. It skips a codec if the id differs, if it is not a decoder, if it has `AV_CODEC_CAP_HARDWARE`, or if it is `libopenh264` (pref-gated). A codec with `AV_CODEC_CAP_EXPERIMENTAL` is used only as a fallback. The first codec left is used. It does not call `avcodec_find_decoder` and does not look at names.
  - What this means: a decoder named `h264_wave511` with id `AV_CODEC_ID_H264` is picked if it comes before `ff_h264_decoder` in `codec_list[]` and does not set the HARDWARE or EXPERIMENTAL flags. Configure builds `codec_list.c` in the order of the `extern` lines in `allcodecs.c`. The patch puts the new line just before `ff_h264_decoder`. In the build, `codec_list.c` line 237 is `&ff_h264_wave511_decoder` and line 238 is `&ff_h264_decoder`.
  - `FFmpegDecoderModule::Supports` uses the same function, so `canPlayType` and `isTypeSupported` stay as they are.
- Nothing rejects a codec by name. The only `strcmp` calls are for `libopenh264`.
- Output pixel formats: `ChoosePixelFormat()` (the `get_format` callback) and `SetChromaPlaneGeometryFromAVFormat()` take only planar YUV 4:2:0, 4:2:2 and 4:4:4 at 8, 10 and 12 bits, plus GBRP. **NV12 is not accepted on the software path.** The decoder must output `AV_PIX_FMT_YUV420P` (I420). A decoder that sets `avctx->pix_fmt` itself never goes through `get_format`.
- `CreateImage()` checks `FramePlanesFitBackingBuffers()`: every plane must lie inside one of `frame->buf[]`. Frames have to be refcounted and come from `ff_get_buffer()`, or have their own `AVBufferRef`.
- `get_buffer2`: `CUSTOMIZED_BUFFER_ALLOCATION` is defined (libavcodec 58, libavutil 56). `GetVideoBuffer()` gives out a shared-memory `PlanarYCbCrImage` texture when the codec has `AV_CODEC_CAP_DR1`, the format is YUV420P/444P and `lowres == 0`. Otherwise it falls back to `avcodec_default_get_buffer2`. If the decoder sets DR1 and calls `ff_get_buffer()`, the driver writes the picture straight into Firefox's texture memory, and `CreateImage()` then wraps that image with no further copy.
- Extradata and bitstream: Firefox passes the MP4 `avcC` as `extradata` and AVCC length-prefixed samples (MP4 files and Media Source alike). The Wave511 wants Annex-B. FFmpeg 4.3's `AVCodec.bsfs = "h264_mp4toannexb"` applies the filter inside libavcodec, before the decoder's `receive_frame` sees the packet. The filter puts SPS and PPS in front of IDRs.
- Threading: Firefox sets `thread_count` from 1 to 8 and `FF_THREAD_SLICE|FF_THREAD_FRAME`. A codec without frame or slice thread caps is forced to `thread_count = 1` by `validate_thread_parameters()`, unless it sets `AV_CODEC_CAP_AUTO_THREADS`. The draft sets AUTO_THREADS so it can hand Firefox's thread count to the inner software decoder.
- Send/receive contract: Firefox treats `EAGAIN` from `avcodec_send_packet` as a decode error. It calls `avcodec_receive_frame` until `EAGAIN`. In FFmpeg 4.3, `send_packet` returns `EAGAIN` while the bsf still holds a packet. So `receive_frame` must always pull the pending packet (`ff_decode_get_packet`) before it returns `EAGAIN`. The draft does that.
- Timestamps: Firefox reads `frame->pts`, `frame->pkt_dts`, `frame->pkt_duration` and `key_frame`. Hardware reorders pictures, so every fed access unit carries a 64-bit tag and the driver returns the tag of the displayed picture.

No Firefox check would reject `h264_wave511`.

## 3. Chosen approach

**A libavcodec decoder `h264_wave511`, dropped into the Netfarer bundle as `lib/libavcodec.so.58`.**

Alternatives that were rejected:
- Use the `h264_v4l2m2m` name path: Haiku has no V4L2, and the path is compiled out (`MOZ_USE_HWDECODE`).
- Patch `libxul` or build a new Firefox decoder module: needs a rebuild of several hours, and the handoff says no Firefox rebuild until a local frame moves.
- Put the device calls in an `LD_PRELOAD` shim: the decoder choice and the frame layout still live in libavcodec, so the shim would end up rewriting libavcodec anyway.

### Files added to FFmpeg 4.3

All in `~/beacon/local-build/ffmpeg-wave511_v1/`:

| File | What |
|---|---|
| `libavcodec/wave511dec.c` | The decoder (LGPL-2.1-or-later, `Copyright (c) 2026 The Beacon Project`, the standard FFmpeg header). It uses no vendor, Linux or Chips&Media code. |
| `include/wave511_stream_draft.h` (copied to `libavcodec/`) | **Draft** streaming ioctl contract (MIT). See section 5. |
| `allcodecs.c` | `extern AVCodec ff_h264_wave511_decoder;` just before `ff_h264_decoder`. |
| `libavcodec/Makefile` | `OBJS-$(CONFIG_H264_WAVE511_DECODER) += wave511dec.o` |
| `configure` | `wave511` added to `HWACCEL_AUTODETECT_LIBRARY_LIST`. `h264_wave511_decoder_deps="wave511"`, `_select="h264_mp4toannexb_bsf h264_decoder"`. Autodetect only when `target_os=haiku` and `Drivers.h` defines `B_DEVICE_OP_CODES_END`. |
| `tools/build.sh` | Cross-build script that uses the package's configure options. |

AVCodec flags: `AV_CODEC_CAP_DELAY | DR1 | AVOID_PROBING | AUTO_THREADS`, internal `SETS_PKT_DTS | INIT_CLEANUP`, `pix_fmts = { YUV420P }`, `wrapper_name = "wave511"`. **Not** `AV_CODEC_CAP_HARDWARE`.

### Decoder flow

1. `init`: `BEACON_WAVE511=0` in the environment forces software. A value starting with `/` picks one node. Otherwise the decoder scans `/dev/video/wave511/*`. For each node it calls `open()`, then `WAVE511_STREAM_OPEN` (H.264, at most 1920x1088). It uses the first node that accepts.
2. `receive_frame` on the hardware path:
   - If a picture is ready: `ff_get_buffer()` (Firefox's texture), then `GET_FRAME` with I420 plane pointers and strides. If the driver can only give NV12, it copies into a bounce buffer and de-interleaves. Then it restores pts, dts, duration, pos and key from the tag table.
   - Otherwise it pulls one packet from the bsf. At end of stream it sends `FLUSH(drain=1)`. Then `FEED` with tag. On `B_WOULD_BLOCK` (ring full) the packet stays pending.
   - Then `DECODE`. `SEQ_CHANGED` sets the size with `ff_set_dimensions` (crop applied), `pix_fmt = YUV420P`. `DISPLAY` means output on the next pass. `NEED_INPUT` means pull again; with no packet waiting, that returns `EAGAIN`. `EOS` returns `AVERROR_EOF`.
3. `flush` (seek): drop the pending packet, the tag table and the replay list, then `FLUSH(drain=0)`.

### Fallback to software

- **At open:** the driver node is missing (driver not loaded, other board), `open()` fails, `STREAM_OPEN` returns `B_BUSY` (a second video element, e.g. an ad preloading next to the main video), the firmware is not running, or no output format is usable. In all these cases `init` opens a private `AVCodecContext` for the software `h264` and proxies through it. Firefox still sees one decoder and one codec name. The inner context gets the bsf's Annex-B extradata, not the avcC, because the packets it receives are already Annex-B. With option `sw_direct` (default 1), the inner context uses Firefox's `get_buffer2` and `opaque`. `GetVideoBuffer()` reads only fields of the context it is passed, so the zero-copy shared-memory path still works. Thread count comes from Firefox's request.
- **Mid-stream:** three hardware errors in a row (`DECODE`, `GET_FRAME`), a refused `FEED`, a stall, or a sequence the hardware refuses all cause failover. Failover closes the device, opens software, and replays every packet since the last keyframe. The decoder keeps refs to them, up to 600 packets or 8 MiB; past that, software waits for the next IDR. Pictures with pts at or below the last one the hardware showed are dropped, so nothing is shown twice.
- Known gap in the draft: one `GET_FRAME` error below the three-error threshold is returned as `AVERROR_EXTERNAL`, and Firefox takes that as a fatal decode error. Before board tests, change it to fail over at once on a `GET_FRAME` error.

This handles busy and missing devices without Firefox noticing. It does not help when the device opens and then returns wrong pictures with no error. The checksum test in section 6 covers that.

## 4. YouTube: making it send avc1

The Wave511 does H.264 and H.265 only. In the 2026-11-30 test, YouTube sent VP9 in WebM.

What was learned before (PICKUP.md): with AV1 on, YouTube stayed on a black ad. With `media.av1.enabled=false` and `media.av1.use-dav1d=false` and WebM on, VP9 played. Setting `media.webm.enabled=false` brought the black ad back. That pref turns off every WebM container, including Opus-in-WebM audio and the WebM ads. **Keep `media.webm.enabled` true.**

Firefox 160 has no `media.mediasource.webm.enabled` pref. The pref that removes VP9 from Media Source only is `media.mediasource.vp9.enabled`. It is checked in `MediaSource::IsTypeSupported` for both `video/mp4` and `video/webm`, and it leaves `audio/webm` (Opus) and plain `<video>` WebM alone. But `IsVP9Forced()` turns VP9 back on whenever `gfxVars::CanUseHardwareVideoDecoding()` is false. On Haiku that comes from `gfxPlatform::InitHardwareVideoConfig()`: `GfxInfoBase` has no driver data and Haiku has no platform hook. A user force-enable takes priority over a blocklist entry (`FeatureState::GetValue`). So the combination is:

```
user_pref("media.av1.enabled", false);                          // already shipped
user_pref("media.av1.use-dav1d", false);                        // already shipped
user_pref("media.mediasource.vp9.enabled", false);              // MSE: no VP9
user_pref("media.hardware-video-decoding.force-enabled", true); // stops IsVP9Forced(); read at startup
// media.webm.enabled stays at its default (true). Do not add it.
```

Expected result: `MediaSource.isTypeSupported('video/webm; codecs="vp9"')` and `('video/mp4; codecs="vp09.00.10.08"')` turn false. `avc1.*` stays true. `audio/webm; codecs="opus"` stays true. YouTube should then send avc1 video with Opus or AAC audio. Check this on the board before the decoder goes in, because it also takes software H.264 load off VP9. Side effects to watch: `about:support` will list hardware video decoding as force-enabled. On Haiku nothing else uses that variable for decoding (no VA-API/D3D path is compiled). If `media.hardware-video-decoding.failed` is ever set true, it force-disables the feature and VP9 comes back.

YouTube's 1080p avc1 is High profile (`avc1.640028`). The decoder asks the driver for at most 1920x1088.

## 5. Driver interface needed (draft, not the driver's header)

On 2026-12-03, `wave511_ioctl.h` (version 5) has only `WAVE511_GET_INFO`, `WAVE511_DECODE_TEST` (one whole clip per call) and `WAVE511_LOAD_FIRMWARE`. The streaming calls are still being written. The decoder is coded against `wave511_stream_draft.h`. Its op codes start at `B_DEVICE_OP_CODES_END + 0x5120` so they do not overlap the existing ones. The calls are:

- `OPEN {version, codec, ring_kib, extra_fb, max_w, max_h → formats, fw_version}`. Returns `B_BUSY` when the single instance is taken.
- `FEED {data, size, tag → queued, free}`. Returns `B_WOULD_BLOCK` when the ring is full.
- `DECODE → {result bits SEQ_CHANGED/DECODED/DISPLAY/NEED_INPUT/EOS/SKIPPED/RING_FULL, pic and crop size, min_fb, profile/level, display_tag, display_key, hw_usecs}`.
- `GET_FRAME {format I420|NV12, plane[3], stride[3], plane_size[3] → width, height, tag}`. The driver copies into user memory with `user_memcpy` and clears the display flag.
- `FLUSH {drain}` and `CLOSE`.

What the decoder needs from the real API, whatever it ends up called: per-AU tags returned with the displayed picture, a "ring full" status separate from errors, I420 output with caller strides (otherwise NV12 plus the de-interleave copy), a busy status at open, and instance teardown on `close()` so a crashed content process frees the decoder. When the real header lands, replace the include and the op names in the "shim" block of `wave511dec.c`.

## 6. Test steps

Laptop (done):
1. `tools/build.sh <new dir>` configures and builds. `codec_list.c` puts `h264_wave511` before `h264`. See the build result below.

Board, in this order, each image built and booted as usual (never hot-copied):
1. Prefs only, stock libavcodec: add the two prefs from section 4 to a copy of the profile. On YouTube, check `isTypeSupported` for vp9 (false) and avc1 (true). Play the Action Retro video and the ad before it. Confirm that "Stats for nerds" says `avc1`, and that the picture and ad play (software, slow). If the ad goes black, record which codec it asked for before changing anything.
2. Driver streaming self-test: a small userland tool links the same `wave511dec.c` through a normal libavcodec (or `ffmpeg -c:v h264_wave511`, from a build with programs enabled) and decodes `/tmp/nf-vid/h264.mp4`. Compare the FNV-1a of the first luma plane with the software reference, the same checksum as `wave511_h264_test`.
3. Fallback checks with the new library in `~/nf/lib`: (a) `BEACON_WAVE511=0`: plays in software. (b) Driver missing (image without it): plays in software. Netfarer's FFmpeg log shows "Wave511 unavailable". (c) Two `<video>` elements at once: the second one logs busy and plays in software.
4. `file:///boot/home/nf/vid/mse2.html` (fragmented baseline over Media Source), then a 720p and a 1080p High-profile file, then YouTube 720p and 1080p. Watch for dropped frames in "Stats for nerds" and CPU in ProcessController.
5. Seek, pause and tab switch on YouTube. These exercise `flush` and teardown.

The library goes into `~/nf/lib/`, replacing `libavcodec.so.58.91.100` (keep the old file under a new name; do not delete it). A new browser process is needed, because the FFmpeg link is cached for the life of the process.

## 7. Build result and blockers

Built on the laptop 2026-12-04 with `tools/build.sh build_v2`:

- `~/beacon/local-build/ffmpeg-wave511_v1/build_v2/libavcodec/libavcodec.so.58`: 12227680 bytes, SHA-256 `43949a451312316389591d478de1a518b931982b69601f516b8ad5f80c9b790e`. It is not stripped, matching the package's `--disable-stripping`.
- Soname `libavcodec.so.58`. NEEDED is exactly the original's list: `libswresample.so.3 libavutil.so.56 libz.so.1 libroot.so`. The first build (`build_v1`) also pulled in `libiconv.so.2` and `liblzma.so.5` from the sysroot, so v2 adds `--disable-iconv --disable-lzma`.
- The 223 exported functions are the same set as the package's `libavcodec.so.58.91.100`. Every `LIBAVUTIL_56` and `LIBSWRESAMPLE_3` import resolves against the package's own `libavutil.so.56.51.100` and `libswresample.so.3.7.100`. The new libroot imports are only `open close opendir readdir closedir getenv strerror __ioctl`.
- `wave511dec.c` compiles with no warnings under `-Wall -Wextra` (without unused-parameter, sign-compare and missing-field-initializers).
- The patch against stock 4.3 is `patches/ffmpeg-4.3-wave511_v1.patch`. It covers `configure`, `allcodecs.c`, `Makefile`, the new decoder and the draft header.

Not done, and blockers:
- **The driver has no streaming ioctls yet.** The decoder compiles against `wave511_stream_draft.h`. On a board today, `STREAM_OPEN` fails and the library falls back to software, so it plays like the stock library. Hardware decode waits for the driver's streaming API and the shim update.
- Not run anywhere. No riscv64 Haiku user space exists on the laptop. The software fallback, the `sw_direct` get_buffer2 handoff and the bsf/extradata handling need test step 3 on a board.
- Single `GET_FRAME` errors are fatal to Firefox (section 3, known gap).
- The prefs in section 4 are a reading of the source and have not been tried on YouTube.

## v2: ported to ioctl v6 (2026-12-04)

The decoder now talks to the real driver API: `wave511_ioctl.h` version 6 (`WAVE511_STREAM_OPEN / FEED / DECODE / GET_FRAME / FLUSH / INFO`, documented in `haiku/docs/beacon/WAVE511-DECODE.md`, "API (ioctl version 6)"). The draft header is gone from the build. Everything lives in a new folder, `~/beacon/local-build/ffmpeg-wave511_v2/`. v1 was not touched.

### What changed in `wave511dec.c`

- **Header.** `libavcodec/wave511_ioctl.h` is a byte-for-byte copy of the driver header (MIT header kept, SHA-256 `5ae23e1f…0f46`, the same as `haiku/src/add-ons/kernel/drivers/video/wave511_jh7110/wave511_ioctl.h`). It is listed in `SKIPHEADERS`. The decoder stays LGPL-2.1-or-later.
- **Open.** The decoder scans `/dev/video/wave511/*` (or uses `BEACON_WAVE511=/path`). For each node: `open()` (a second open gets `B_BUSY`, which means another decoder owns it, so it uses software), `WAVE511_GET_INFO` (the version must be 6, otherwise software), `WAVE511_LOAD_FIRMWARE` (returns `B_OK` if the firmware already runs), then `STREAM_OPEN` (H.264, driver default max 1920x1920, `queue_frames` 4, ring at the driver default of 1 MiB). `close()` is the teardown. There is no CLOSE ioctl any more.
- **Feed.** Each AVPacket (one access unit, Annex-B after `h264_mp4toannexb`) goes in one `FEED` with `WAVE511_FEED_PTS`. A partial `accepted` means the ring is full: the rest stays pending and is retried with the same flags after `DECODE`/`GET_FRAME`, so the PTS is pushed once, on the call that takes the last byte. The value fed as "pts" is a 64-bit tag. A 256-slot table maps it back to the packet's pts, dts, duration, pos and key flag when `GET_FRAME` returns `WAVE511_FRAME_HAS_PTS`. The Annex-B SPS/PPS (bsf `par_out` extradata) are fed without a PTS after open and after every flush ("sending SPS/PPS before it is always safe").
- **PTS FIFO guard.** The driver FIFO has 64 entries and drops the oldest when full. The decoder counts AUs fed minus pictures decoded (`DECODE.pictures`). At 40 it stops returning EAGAIN and waits in `DECODE` (20 ms) for pictures instead. If the VPU says `NEED_DATA` it is fed anyway, so AUs without a picture cannot wedge it.
- **Decode.** `DECODE` uses `timeout_us` 0 while the caller can send more, so the VPU works while Firefox demuxes. It uses 20 ms when the decoder holds data the ring cannot take, after EOS, at the FIFO limit, or after a pass that moved nothing. `max_pictures` is 0. Status flags handled: `NEED_DATA` (pull the next packet, or return EAGAIN), `FRAME_READY`, `QUEUE_FULL`/`BUSY` (frames are always taken first), `END` (drain, then `AVERROR_EOF`), `SEQ_CHANGED` (drain, then fail over to software, see below). The bsf is always empty when EAGAIN is returned, as Firefox requires.
- **Frames.** `GET_FRAME` (`WAVE511_FMT_I420`) copies into a bounce buffer, never NULL (NULL would drop the picture). The first call uses 4 KiB and `B_BUFFER_OVERFLOW` gives the size needed. `B_WOULD_BLOCK` means none is waiting. Then `ff_get_buffer()` (Firefox's texture under DR1) and three `av_image_copy_plane()` calls from the tightly packed, cropped planes into the frame, honouring each `linesize`. The size comes from the frame (`ff_set_dimensions` when it changes).
- **Flush (seek).** `avcodec_flush_buffers` → `WAVE511_STREAM_FLUSH`, which resets the tag, FIFO and replay state. SPS/PPS go in again before the next AU, because the driver may have recreated the instance.
- **Drain.** At bsf EOF: `FEED(size 0, WAVE511_FEED_EOS)`, then `DECODE` (20 ms) and `GET_FRAME` until `END`.
- **Read-only options for tests:** `hw_active` (1 while on the hardware) and `hw_frames` (pictures from the VPU). New options: `queue_frames` (default 4), `ring_kib` (0 = driver default), `err_failover` (default 1). `extra_fb` was removed because v6 has no such field.

### Failover (the flagged gap, fixed)

Every hardware error now switches to software **at once**, with no error counter. This covers: any `FEED`/`DECODE`/`FLUSH` error return, any `GET_FRAME` error other than `B_WOULD_BLOCK`/`B_BUFFER_OVERFLOW` (so a single frame-copy error also fails over), a size that does not fit, a picture flagged `WAVE511_FRAME_ERROR` (with `err_failover`=1), `SEQ_CHANGED`, `FEED` refused after `END`, and no progress for 3 s. Failover closes the descriptor (which frees the decoder for another context), opens the private software `h264` context, and replays every packet since the last keyframe (up to 600 packets or 8 MiB; past that, software restarts at the next IDR). It also replays the packet still pending and, after EOF, the drain. Pictures with pts at or below the last one the hardware showed are dropped. New frames that come out while the replay is going in are kept in a 16-frame queue and returned first, where v1 discarded them. A hardware error is never returned to the caller. The only error that can still surface is the software decoder failing to open, for example out of memory.

### Build result (v2)

`tools/build.sh build` (same configure options as v1; `build.sh` now finds its own folder) on 2026-12-04:

- `~/beacon/local-build/ffmpeg-wave511_v2/build/libavcodec/libavcodec.so.58`: 12228096 bytes, SHA-256 `141f32b2646b2a767f6f865b2f2677fda88b6ce04ab31964107862956899c3e0`. It is not stripped. The build took 28 min at `-j3`.
- Soname `libavcodec.so.58`. NEEDED is exactly the original's list: `libswresample.so.3 libavutil.so.56 libz.so.1 libroot.so`.
- The 238 exported dynamic symbols (functions and data) match the package's `libavcodec.so.58.91.100` exactly.
- Imports: all 208 `LIBAVUTIL_56` and `LIBSWRESAMPLE_3` imports resolve against the package's own `libavutil.so.56.51.100` and `libswresample.so.3.7.100`. The only change from v1 is one new import, `av_gettime_relative`, which libavutil 56.51 has. The new libroot imports are `open close opendir readdir closedir getenv strerror __ioctl`, the same as v1, and `__ioctl` is in the sysroot libroot.
- `wave511dec.c` compiles with no warnings under `-Wall -Wextra` (without unused-parameter, sign-compare and missing-field-initializers).
- Patch against stock 4.3: `patches/ffmpeg-4.3-wave511_v2.patch` (54245 bytes). It covers `configure`, `allcodecs.c`, `Makefile` (plus the SKIPHEADERS line), `wave511dec.c` and `wave511_ioctl.h`. Checked: it applies cleanly to a fresh `ffmpeg-4.3.tar.xz` and reproduces `src/ffmpeg-4.3` exactly.
- Test program: `build-avtest/w511_avtest` (SHA-256 `5e4c1b0fa05a451fa095eff50ea7160b43aea06d9df6b1f2ff71c41498dc92da`). It is linked against the package's libavformat/libavutil and the v2 libavcodec. The board runner is `tools/board_avtest.sh`.

### Test program `tools/w511_avtest.c`

A small riscv64 Haiku program (LGPL-2.1-or-later). It links the bundle's `libavformat.so.58`, `libavcodec.so.58` and `libavutil.so.56`, opens an MP4, calls `avcodec_find_decoder(AV_CODEC_ID_H264)` (the first non-HARDWARE H.264 decoder, the same one Firefox's `FindSoftwareAVCodec()` gets), and sets `thread_count` 1..8 and slice+frame threads like Firefox. It uses the default `get_buffer2` and runs the send_packet/receive_frame loop, counting EAGAIN from send as an error the way Firefox does. It prints the decoder name, the path (`hardware`, `software`, or `hardware, then software (failover)`, read from the `hw_active`/`hw_frames` options and the `Wave511` log lines), frames, fps, the FNV-1a 32 of frame 0's Y/U/V (the same sums as `wave511_h264_test --stream`), errors, and pts going backwards. Options: `--frames N`, `--sw` (force_sw), `--threads N`, `--seek-at N` (seek to 0 plus `avcodec_flush_buffers`, which exercises `STREAM_FLUSH`), `--yuv-out f`, `-v`. Build: `tools/build_avtest.sh` → `build-avtest/w511_avtest`.

Expected frame-0 sums (laptop ffmpeg on the same files, `local-build/nf-vid_v1` and `nf-vid_v2`):

| clip | size | Y | U | V |
|---|---|---|---|---|
| h264.mp4 (tiny) | 320x180 | 0xa6980bb5 | 0xf049692c | 0x41269292 |
| h264-720p-high.mp4 | 1280x720 High | 0x50c60e7d | 0x4a47b020 | 0xfc659149 |
| h264-1080p-baseline.mp4 | 1920x1080 | 0xf60b9f6b | 0xe4383a07 | 0xb809ddad |
| h264-1080p-clean10.mp4 | 1920x1080 | 0x92ed0248 | 0x61755d80 | 0xa9b2ed8b |
| h264-720p-big.mp4 | 1280x720 | 0xc3101a80 | 0x837f883d | 0x89be5b9c |

The software run (`--sw`) and the hardware run must print the same sums.

### Board run

Copy `build-avtest/w511_avtest`, `build/libavcodec/libavcodec.so.58` and `tools/board_avtest.sh` to `/boot/home/w511v2/`. The bundle in `/boot/home/nf` is not changed: the new library comes first in `LIBRARY_PATH` only for these runs. Then:

```
sh /boot/home/w511v2/board_avtest.sh
```

For a single clip:

```
D=/boot/home/nf; LIBRARY_PATH=/boot/home/w511v2:$D/lib:$D/netfarer:%A/lib:/boot/system/lib /boot/home/w511v2/w511_avtest /boot/home/vid2/h264-720p-high.mp4
```

Pass: `path: hardware`, all frames decoded, `errors: 0`, and frame-0 sums equal to the table above and to the `--sw` run. If a run prints `hardware, then software (failover)`, the decode still has to finish with the right sums. The `Wave511: ... switching to software` line names the cause.

### Open risks (v2)

- Nothing has run on a board yet. The laptop has no riscv64 Haiku user space.
- The PTS mapping assumes one decoded picture per fed AU, as the driver does. If the firmware skips pictures, the mapping shifts. Field-coded or picture-less AUs only skew the FIFO guard, which `NEED_DATA` overrides.
- `SEQ_CHANGED` (an in-band resolution or profile change) fails over to software for the rest of that context, instead of re-opening the stream. Firefox normally builds a new decoder on an SPS change, so this should be rare. If the old decoder is not closed before the new one opens, the new one gets `B_BUSY` and runs in software.
- `WAVE511_FRAME_ERROR` fails over. A stream that starts at a non-IDR point might trip this on its first picture. It is safe, but it costs the hardware for that context. Set `err_failover=0` to show concealed pictures instead.
- Every picture is copied twice: driver to bounce buffer, then bounce buffer to frame (about 3 MB per 1080p picture). A direct copy when the frame layout is tightly packed is a later optimisation.
- The hardware path does not report SAR or colour metadata. Firefox takes these from the container.
- Only one decoder holds the VPU. A preloading second video (an ad) that opens first keeps it, and the main video runs in software.

## Licence

FFmpeg 4.3 is LGPL-2.1-or-later. The HaikuPorts package was configured with `--enable-version3`, so as shipped it is LGPLv3. The rebuild keeps `--enable-version3`. `wave511dec.c` is LGPL-2.1-or-later, which is compatible both ways. The draft ioctl header is MIT, like the driver header. Shipping a modified `libavcodec.so.58` beside Netfarer means publishing the FFmpeg changes (the patch plus `wave511dec.c`) together with that release, and keeping it a separate, replaceable shared library. It already is one.
