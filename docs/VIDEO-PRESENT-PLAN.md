# Netfarer video present path on Haiku (Orange Pi RV / JH7110)

Date: 2026-12-04. Status: stages 2 and 1b built into a riscv64 libxul (opt-in, `NETFARER_COMPOSITOR=haiku`). Nothing in this document has run on a board yet. Patches and notes: `~/beacon/local-build/nf-present_v1/`.

Line numbers refer to `~/beacon/firefox/ff160/src/firefox-160.0.1` as of 2026-12-04, before the patches below.

## 1. The problem, measured

The Wave511 now decodes H.264 (decode CPU fell from ~45% to ~5%). A 720p video still shows 3-7 fps. In `top`, Renderer is at ~17.7% and SwComposite at ~16.5% of 4 cores, so each holds most of one core, and app_server is at ~4.5-6%. A second agent's runs (nf-swdraw_v1) gave 6.2 fps with the video scaled to 1264 px and 8.4 fps at exactly 1:1. Both threads stayed saturated in both runs. Drawing is the limit, not decoding.

## 2. How a video frame reaches the screen today

1. **Decoder → texture.** `libavcodec` (h264_wave511) writes YUV420P into a shared-memory `PlanarYCbCrImage`. In the parent, `RenderBufferTextureHost` wraps those planes for SWGL with no copy (`gfx/webrender_bindings/RenderBufferTextureHost.cpp`, `MapPlane` at :218; `RenderTextureHostSWGL::UpdatePlanes` at `RenderTextureHostSWGL.cpp:14`).
2. **Display list.** `BufferTextureHost::PushDisplayItems` (`gfx/layers/composite/TextureHost.cpp:615-646`) pushes the YCbCr image with `PREFER_COMPOSITOR_SURFACE` and `SUPPORTS_EXTERNAL_BUFFER_TEXTURES`. The second flag is set because `RenderCompositorSWGL::SupportsExternalBufferTextures()` returns true (`RenderCompositorSWGL.h:58`).
3. **Promotion.** WebRender tries to promote the YUV image to a compositor surface: Overlay first, then Underlay (`gfx/wr/webrender/src/tile_cache/mod.rs:2395-2545`, `can_promote_to_surface` at :1456). With `ImageRendering::Auto` and the external flag, it becomes an *external* surface that carries the `ExternalImageId` (:1823-1830). After that the video is not drawn into picture tiles. It is composited directly.
   - Failure reasons that apply here: a complex clip (rounded corners) on an Overlay (`OverlayNeedsMask`, :1530; only the Layer compositor supports rounded clips), an Underlay with a mask and no opaque backdrop (`UnderlayAlphaBackdrop`, :1545), a non-2D transform, or a non-root tile cache. When promotion fails, the Renderer thread rasterises the YUV into tiles every frame (`Blit`). Run test 0 below to see which case YouTube hits.
4. **Composite.** Software WebRender always wraps the RenderCompositor in `SwCompositor` (`gfx/webrender_bindings/src/bindings.rs:2225-2231`). With `use_native_compositor == false` (the default: `RenderCompositor::ShouldUseNativeCompositor()` returns false, `RenderCompositor.h:126`), it creates the SwComposite thread (`gfx/wr/webrender/src/compositor/sw_compositor.rs:1201-1211`). It composites every tile and every external surface in the dirty rect with SWGL's composite code (YUV: `composite_yuv`, :556-640). The Renderer thread steals bands of the same jobs in `wait_for_composites` (:1120). That is why the two threads show the same load. `gfx.webrender.compositor=false` cannot remove SwComposite: it only changes the GL paths.
   - SWGL's pixel code is written for 128-bit SIMD. `gfx/wr/swgl/src/vector_type.h:6-20` has SSE2 and NEON paths only. On riscv64 without V, clang lowers the generic vectors to scalar code, so each pixel costs several times what it does on x86.
5. **Into the window.** `RenderCompositorSWGL::AllocateMappedBuffer` (`RenderCompositorSWGL.cpp:73-166`) locks the widget DrawTarget from `nsWindow::StartRemoteDrawingInRegion` (`widget/haiku/nsWindow.cpp:696`). That DrawTarget is `HaikuWindowBuffer::mBackBitmap`, a `B_RGBA32` BBitmap wrapped by a Skia data DT (`widget/haiku/HaikuWindowBuffer.cpp:36-95`). SWGL composites straight into it. Only one dirty rect is kept per frame (`max_update_rects = 1`, `RenderCompositorSWGL.cpp:299`).
6. **Present.** `HaikuWindowBuffer::EndRemoteDrawingInRegion` (:97-176) memcpys the dirty bounds from back to front (:117-143). It then locks the BWindow, calls `DrawBitmap(mFrontBitmap, r, r)` and `Sync()` (:149-166). The Renderer thread blocks until app_server has drawn. `Draw()` from app_server (exposes) repaints from the front bitmap (`DrawToView`, :178-195).
7. **app_server.** For a `B_RGBA32` bitmap in `B_OP_COPY`, `BitmapPainter` takes the unscaled row-copy path (`~/beacon/haiku/src/servers/app/drawing/Painter/bitmap_painter/BitmapPainter.cpp:111-120`). A YCbCr bitmap would be converted whole on every draw (`_ConvertColorSpace`, :259-300: a new BBitmap plus `ImportBits`), so sending app_server YUV is no shortcut. `AccelerantHWInterface::_CopyBackToFront` then copies the dirty area into the **uncached** frame buffer alias (see `haiku/docs/beacon/DC8200-OVERLAY.md` §3): 3.7 MB of uncached stores per 720p frame.

Per 720p frame on the current path: YUV→BGRA plus a 1.3% scale in scalar-emulated SIMD on two threads, a 3.6 MB back→front memcpy, a blocking DrawBitmap (app_server row copy), and a 3.7 MB uncached copy to scanout.

## 3. Options considered

| Option | What it removes | Verdict |
|---|---|---|
| A. Tune the SWGL path (nf-swdraw_v1 patches 01 scalar 1:1 YUV fast path, 02 more SwComposite threads) | part of the YUV cost | Superseded by B. The 1:1 run only gained 35%. Still a fallback if B fails on the board. |
| **B. Haiku native compositor for SWGL** (`RenderCompositorHaikuSWGL`) | the SwComposite thread and all SWGL compositing. Video pixels never pass through SWGL. | **Chosen for stage 2.** Uses SwCompositor's existing `use_native_compositor` mode (the mode macOS and Wayland use), with no Rust changes. |
| C. Full `NativeLayerHaiku` (NativeLayerRoot / SurfacePool like CoreAnimation or Wayland) and `RenderCompositorNativeSWGL` | same as B | Rejected for now. `RenderCompositorNative` assumes GL contexts and a GL SurfacePool (`RenderCompositorNative.cpp:33-52`, `MOZ_RELEASE_ASSERT(mSurfacePoolHandle)`). That is much more code for the same effect. |
| D. Video in a child BView with DrawBitmap(B_YCbCr422) | | Rejected. app_server converts the whole YCbCr bitmap on every draw (item 7). A child view would also fight WebRender's z-order. |
| E. Video as an app_server overlay (`B_BITMAP_WILL_OVERLAY` + `SetViewOverlay`) or direct DC8200 overlay 0 | all video pixel work in the browser and app_server, and the uncached copy | **Stage 3**, built on B. Needs the accelerant hooks (DC8200-OVERLAY.md §4). |

## 4. Chosen design

### Stage 2 (written, compiled): `RenderCompositorHaikuSWGL`

New files `gfx/webrender_bindings/RenderCompositorHaikuSWGL.{h,cpp}` (MPL 2.0), selected in `RenderCompositor::Create` under `MOZ_WIDGET_HAIKU` when `NETFARER_COMPOSITOR=haiku` is set. Without that variable, nothing changes.

- `ShouldUseNativeCompositor()` returns true. `SwCompositor::new(..., use_native_compositor = true)` then creates **no SwComposite thread** (`sw_compositor.rs:1201`). It forwards create/destroy surface and tile, attach external image, add surface, start compositing and end frame to us (:1625-1990).
- **Tiles.** `CreateTile` allocates one BGRA buffer per picture-cache tile (tile size × 4 bytes per row). `MapTile` returns the pointer at the valid rect, and SWGL rasterises into it (`sw_compositor.rs:1765-1820`). Tiles are retained, so a frame where only the video changes rasterises nothing.
- **Composite** in `CompositorEndFrame`, on the Renderer thread, into the widget's back BBitmap through the unchanged `StartRemoteDrawingInRegion` / `EndRemoteDrawingInRegion`:
  - the damage rect is filled with the clear colour, unless an opaque video covers it;
  - surfaces are drawn in `AddSurface` order. Opaque tiles are row `memcpy`. Transparent tiles use an integer premultiplied OVER with fast paths for alpha 0 and 255. Scaled surfaces (pinch zoom) use nearest neighbour;
  - tiles fully hidden by an opaque video above them are skipped;
  - external surfaces: the RenderTextureHost comes from `RenderThread::GetRenderTexture(id)` → `AsRenderTextureHostSWGL()->MapPlane()`. That is the same zero-copy view SWGL uses, with no lock and no texture.
    - I420 and NV12 at 8 bits are converted by a table-driven fixed-point YUV→BGRA converter (BT.601, 709 and 2020, narrow and full range).
    - The 1:1 path computes chroma once per two pixels. The scaled path does bilinear luma and point chroma (nearest when the CSS asks for crisp or pixelated).
    - BGRA external images are blitted.
    - Other formats (10-bit) fill grey and print one line.
  - The YUV work is split into horizontal bands: the Renderer thread plus `NETFARER_COMPOSITOR_THREADS` helpers (default 2, threads named `NfComposite`).
- **Damage** is ours, not only WebRender's. It is the union of:
  - the `StartCompositing` dirty rect;
  - every mapped tile's dirty rect in device space;
  - every external surface that got `AttachExternalImage` this frame (WebRender calls it every built frame, `tile_cache/mod.rs:1966-1972`);
  - any surface whose bounds, transform or clip changed, or that appeared or vanished;
  - destroyed tiles' old rects.
  It is a full window on resize, on `Resume`, on the first frame and when the z-order changes. `redraw_on_invalidation = false`: tiles are retained and exposes are served from the widget's front bitmap.
- `MaybeReadback` recomposites the last frame into the caller's buffer. In native mode, framebuffer 0 holds nothing, so screenshots would otherwise be black.
- `NETFARER_COMPOSITOR_STATS=1` prints a line every 2 s to stderr: frames/s, presents/s, damage and video pixels per present, composite ms (of which video ms), present ms (memcpy + DrawBitmap + Sync) and tiles mapped.

What it does not do:
- Rounded clips on compositor surfaces. WebRender only gives them to the Layer compositor, and a line is printed once.
- Non-axis-aligned transforms. WebRender never promotes those.
- 10-bit video.

Expected cost per 720p frame: about 15-20 scalar instructions per pixel for the conversion, split over 3 cores, against several times that in emulated SIMD today. The SwComposite thread is gone. The back→front memcpy and app_server's uncached copy remain. Stage 1b and stage 3 attack those.

### Stage 1b (next, small): one copy to app_server (nf-swdraw patch 03, folded in)

In `HaikuWindowBuffer`, behind env switches so they can be A/B'd without reinstalling:
- `NETFARER_PRESENT_ONECOPY=1`: DrawBitmap straight from `mBackBitmap`, with no front bitmap and no back→front memcpy. Exposes draw the back bitmap under `mRenderingLock`. The risk is a half-composited frame on an expose during a frame, for one refresh.
- `NETFARER_PRESENT_FLUSH=1`: `Flush()` instead of `Sync()`, so the Renderer can start the next frame while app_server copies. The risk is tearing.
This applies to both the old path and stage 2.

### Stage 3: video on an overlay (DrawBitmap first, overlay when offered)

Stage 2 already isolates the video in one place (`CompositeExternal`). Stage 3 adds a presenter choice per external surface:

1. **3a, own BBitmap (any accelerant).** When no layer above the video intersects its rect (the common case once YouTube hides its controls), convert the video into a per-video `B_RGB32` BBitmap at destination size. Leave that rect out of the window bitmap damage and DrawBitmap the video bitmap directly after the page damage. This saves the back→front copy of the video rect. Otherwise fall back to stage 2 for that frame.
2. **3b, overlay.** At startup, probe with `new BBitmap(r, B_BITMAP_WILL_OVERLAY | B_BITMAP_RESERVE_OVERLAY_CHANNEL, space)` and `InitCheck()`. Prefer a Beacon I420/NV12 space (the DC8200 scans both and scales 1/3x-10x, DC8200-OVERLAY.md §1); `B_YCbCr422` is the fallback, which needs an I420→YUYV repack. If the probe works:
   - copy (later: wrap) the decoded planes into the overlay buffer at source size;
   - call `HaikuView::SetViewOverlay(bitmap, srcRect, dstRect, &key, B_FOLLOW_LEFT_TOP, B_OVERLAY_FILTER_HORIZONTAL | B_OVERLAY_FILTER_VERTICAL)` when the video rect changes;
   - fill the video rect in the window bitmap with the key colour, only when the rect changes.
   Controls and subtitles that WebRender composites above the video are ordinary window pixels and show over the key (destination keying, DC8200-OVERLAY.md §4). Per frame there is no YUV→RGB, no window damage for the video and no uncached screen copy. A video frame becomes a flip.
   - The widget needs a small hook: a `CompositorWidget` → `nsWindow` method to set or clear the view overlay, posted to the window thread as `kMsgGeckoInvalidate` is.
   - **Zero copy, stage 3c:** the h264_wave511 decoder hands out frames that live in Wave511 `B_32_BIT_CONTIGUOUS` areas (already in DDR and below 4 GiB), and the overlay driver wraps that area (DC8200-OVERLAY.md §4, "Zero copy"). That needs a frame-area handle through `PlanarYCbCrImage`. It is the last step.
3. Fallback order per frame: overlay → own bitmap → stage 2 composite → (env off) stock SwCompositor.

## 5. Staged plan and status

| Stage | What | Status |
|---|---|---|
| 0 | Measure. Promotion logging (`gfx.webrender.debug.surface-promotion-logging=true`, env `RUST_LOG=webrender=warn`) shows whether the YouTube player is promoted or blitted. nf-swdraw_v1 runs (1:1 vs scaled, prefs) give the baseline. | Prefs and scripts exist in nf-swdraw_v1. Board runs pending. |
| 1b | Present one copy plus Flush, env-gated (`HaikuWindowBuffer`) | **built** (patch 0002, in libxul.so.present-v1) |
| **2** | `RenderCompositorHaikuSWGL`, env `NETFARER_COMPOSITOR=haiku` | **built**: libxul relinked in obj_v1 (0 warnings), board file `nf-present_v1/libxul.so.present-v1` |
| 3a | own-BBitmap present of the video rect | designed |
| 3b | overlay bitmap via accelerant hooks (needs the DC8200 stage-2 accelerant hooks) | designed. Waiting on the accelerant. |
| 3c | zero-copy Wave511 frame → overlay | designed |
| later | Make stage 2 the default on Haiku once it is board-proven, and drop the env switch. Upstreamable shape: a Haiku branch next to the macOS and Wayland ones in `RenderCompositor::Create`. | |

## 6. Risks

- **Promotion fails on YouTube** (rounded player corners → `OverlayNeedsMask`, then `UnderlayAlphaBackdrop`). The video is then rasterised into tiles by SWGL on the Renderer every frame, and stage 2 only removes the tile composite. Test 0 tells. If it happens, the fix is in WebRender policy: allow an Underlay with a mask for this compositor, or report rounded-clip support from the native compositor and clip in `CompositeExternal`.
- **Native-compositor mode is new for software WebRender on a non-macOS/Wayland platform.** The WebRender side is shared and well exercised on macOS (`RenderCompositorNativeSWGL`). The C++ side is new: damage tracking mistakes show as stale rectangles, and resize or tab switch mistakes as garbage. Every case falls back by unsetting the env variable.
- **Memory:** one retained BGRA buffer per tile (1024×512×4 = 2 MiB each), about the same as SWGL's own tile textures today.
- **Underlay correctness:** the video is drawn first and tiles with the cut-out are blended over it. That is correct, but it blends every tile over the video rect each frame (scalar OVER, alpha 0/255 fast paths).
- **Thread pool:** NSPR threads, fork/join under one Monitor. The default of 2 helpers competes with the content process and app_server on 4 cores. Tune with `NETFARER_COMPOSITOR_THREADS` (0-7).
- **Rebuilding libxul brings in two pending source changes:** `js/src/jit/ProcessExecutableMemory.cpp` (JIT mmap hint, `__HAIKU__`; `mmapfix.so` stays harmless) and the `XP_HAIKU` `dom.max_script_run_time` block in `browser/app/profile/firefox.js`. The second one lives in `omni.ja`, not libxul. The board's `omni.ja` is older, so the compiled default of 10 s comes back with a new libxul. Re-apply the 4-byte patch at the new offset (NOTES.md gives it), or install the new `omni.ja` with it.
- **The present path still ends in app_server's uncached copy** until stage 3. If the uncached store rate turns out to be ~100-200 MB/s, a 720p window is capped near 30-50 fps by that alone (DC8200-OVERLAY.md §3).
- **NV12:** stage 2 handles 2-plane YUV, but the stock SwCompositor panics on it (`sw_compositor.rs:1455`). Keep the decoder on YUV420P until stage 2 is the default.

## 7. Licences

Firefox changes are MPL 2.0 with the standard MPL header on the new files. Upstream headers are untouched. The design reads Haiku's app_server (MIT) and the DC8200 notes for facts only. No code was copied from them.
