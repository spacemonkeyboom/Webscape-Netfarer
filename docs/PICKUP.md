# Netfarer pickup, 2026-11-30

Search this file for: `mmapfix`, `libxul`, `165164148`, `libavcodec`, `LIBRARY_PATH`, `Media Source`, `mse2`, `YouTube`, `Action Retro`, `emblem`, `Orange Pi RV`.

Do not put a Rumble screenshot on GitHub, in a release, or in the Beacon image. The user said people get weird about that site. The public HDMI picture is Netfarer on YouTube watching Action Retro. Local test notes may name Rumble files. Those image files stay off the public tree.

Order from the user on 2026-11-30: get YouTube playback working, post that working executable to GitHub, then hardware acceleration, then the full themed and branded browser. The themed build is the one they will use every day. Do not hold the first executable post for the theme. Do not start hardware acceleration or the full theme before the YouTube post.

Netfarer does not go into Beacon until it has hardware acceleration. It must play video. The slow software playback in the 2026-11-30 release does not qualify. Do not add Netfarer to a Beacon image, package set, or release screenshot until a video plays at a watchable rate on the hardware decoder. The GitHub executable can stay up while that work is unfinished.

Nebula and the NVDEC media-kit decoder are X512's (https://github.com/X547). If a file here is taken from that work, keep his copyright header. Do not describe it as ours.

The early post has to say this in plain words: video does play, and it is very slow. It is unusable for watching video until hardware acceleration is done, and that work is next on the list. Do not call that first executable a daily-driver video player.

The GitHub project description was set with the 2026-11-30 release. The live About text is: "Webscape Netfarer: a Firefox-based browser for Beacon and other Haiku-family systems. Mozilla requires a modified Firefox to be rebranded, so this project does not use the Firefox name or logo. We hope other projects can make use of our code." The README opening says the same thing. The release is https://github.com/spacemonkeyboom/Webscape-Netfarer/releases/tag/netfarer-riscv64-2026-11-30 and the source commit is 913393f.

Another developer can point an agent at this file and continue, or copy the named files into a Haiku or RISC-V tree. The text is MIT. Code keeps the licence in its own file. Nothing here is a Mozilla or Netscape trademark.

The running program is Firefox 160.0.1, app name Beacon Project Netfarer, signature `application/x-vnd.Mozilla-Firefox`. The public patches are `firefox/patches/beacon-firefox-160.0.1-riscv64.patch` and `firefox/patches/beacon-netfarer-branding.patch`.

## What is confirmed on hardware

Orange Pi RV, StarFive JH7110, SiFive U74, Sv39, 8 GiB, Haiku `hrev60441+166` riscv64. HDMI is 1920x1080. The user saw the window on the display.

- With `mmapfix.so` preloaded, the browser stays up. Without it, the first GUI launch dies with SIGILL in `nsXPConnect::InitJSContext` because `js::jit::InitializeJit() failed`.
- YouTube's front page can finish loading. Shot: `firefox/test/board_2026-11-30/yt-1332.png` in the Beacon tree. That shot is not in this repository.
- YouTube playback works and is very slow. On 2026-11-30 the user said it was working, reset the video, and the HDMI frame after the commercial is `docs/yt-action-retro-2026-11-30.png`. The video is Action Retro, "NetBSD is Literally Magic," https://www.youtube.com/watch?v=sIerXVZZjLA, length 13:07. The caption in that frame is "version of NetBSD onto this, an absolute dinosaur. So stay tuned." The Liberty Mutual card in the sidebar is an advertisement, not the player. With `media.av1.enabled` and `media.av1.use-dav1d` left on, YouTube stayed on a black advertisement and never drew a frame. With both false, and `media.webm.enabled` left true, the Action Retro picture appeared. Forcing WebM off brought back a black advertisement. Do not turn WebM off. Do not describe this build as smooth, and do not claim the speakers were checked on this YouTube opening. The user had already confirmed picture and audio on another site; those frames stay off this tree.
- A plain file plays. Silent VP9, silent baseline H.264, and H.264 plus AAC all reached the end with `err=0` and a painted frame. Shots: `vid-1423.png`, `vid2-1425.png`.
- Media Source plays a fragmented baseline H.264 file. On 2026-11-30 at 14:59 EST, `file:///boot/home/nf/vid/mse2.html` appended 150166 bytes, reported `err=0`, `320x180`, `readyState` 4, and the clock moved from 1.56 s to 7.60 s. Shots: `mse2a-1459.png`, `mse2b-1459.png`. The user saw that clip move.
- `MediaSource.isTypeSupported` was true, and `canPlayType` was `probably`, for `avc1.42C01E`, `avc1.42E01E`, `avc1.42E01E,mp4a.40.2`, `avc1.4D401E`, `avc1.640028`, `vp9`, `vp9,opus`, `vp8`, and `av01.0.05M.08`. Shot: `mse1-1433.png`.

## What is not confirmed

- Audible sound from the YouTube opening and from the local AAC test. The AAC element finished with `err=0`. Nobody checked the speakers for those two. Picture and audio were confirmed by the user on a different site the same afternoon. Do not publish that site's frames.
- AV1 decode of a real file. Before the preference change, `isTypeSupported("av01.0.05M.08")` was true because `DAV1DDecoder` and `AOMDecoder` strings are in `libxul.so`. No AV1 frame was painted. After `media.av1.enabled` and `media.av1.use-dav1d` were set false, that string became false and `canPlayType` was empty. Shot of that check: `mse3-1539.png` in the Beacon tree, not in this repository. Leave AV1 off for YouTube until a real AV1 file is proven.
- WebGL. The log says `libEGL.so.1` is missing, then `FEATURE_FAILURE_BGL_INIT`. Do not block video on that.
- The Classic theme inside the Firefox window. The Qt shell has it. The Firefox binary on the board still has stock browser chrome.

## Board facts an agent needs

SSH: `user@192.168.0.16`, key `~/.ssh/beacon_board_ed25519`, `IdentitiesOnly=yes`, `UserKnownHostsFile=~/beacon/local-build/known_hosts`. The Wi-Fi MAC is `9c:b8:b4:8c:e9:dc` on `broadcomfullmac/0`, network name IMRICKJAMESBITCH. Ethernet `dwm0` has no link. If that MAC is absent from the laptop neighbor table, the radio left the LAN. Do not scan other addresses. Do not reboot the board unless the user asks. A reset keeps files on `/boot`. It closes the running window.

Install: `/boot/home/nf` is a symlink to `/boot/home/netfarer_v1/netfarer_bundle_v1`. On 2026-11-30 `/boot` had about 121 MiB free of 1.4 GiB. Do not copy Mesa or a second bundle onto it. Do not turn on a verbose `MOZ_LOG`.

Haiku `ps` puts the team id in the Id column, not the first field. `quit application/x-vnd.Mozilla-Firefox` sometimes works. If it does not, `/bin/kill -9 TEAM`. The shell builtin `kill` is the wrong one. `ps` of a team id prints nothing; match the command text. Do not put the word netfarer in a remote command that `ps` would also see, or the ssh line matches itself.

`screenshot -s -f png PATH` captures HDMI. Quit `application/x-vnd.Haiku.screenblanker` first, or the shot is a black 6 KB file. There is no Python on the board. `perl` and `od` are there.

Launch, and keep this environment. `LIBRARY_PATH` replaces Haiku's default search. It does not append.

```
D=/boot/home/nf
export LIBRARY_PATH=$D/lib:$D/netfarer:%A/lib:/boot/system/lib
export FONTCONFIG_FILE=$D/fonts/fonts.conf FONTCONFIG_PATH=$D/fonts
export LD_PRELOAD=$D/mmapfix.so
export MOZ_CRASHREPORTER_DISABLE=1 MOZ_DISABLE_AUTO_SAFE_MODE=1
cd $D/netfarer
./netfarer --no-remote --profile $D/profile file://$D/vid/mse2.html
```

`run.sh shot` fails: headless mode is not supported. Background the GUI with `&` and `disown` if the SSH session must exit. The window still draws on HDMI.

## Fixes another tree can take

### JIT mmap hint

Haiku returns `EFAULT` for a non-`MAP_FIXED` mmap hint at or above `0x8000000000` instead of picking another address. Firefox asks for a 46-bit hint for a 2 GiB JIT reservation. `firefox/mmapfix.c` retries that failure with a null hint. The source change, not yet rebuilt, is `js/src/jit/ProcessExecutableMemory.cpp`: `ComputeRandomAllocationAddress` returns nullptr on `__HAIKU__`, as it already does on OpenBSD.

### Content script watchdog

`dom.max_script_run_time` defaults to 10 and is `mirror: always`. `user.js` does not stop content processes. They kill a long script and log `Script terminated by timeout`. The same line is also logged when a process is already dying, so a line printed only as the process exits is not proof. Confirmed live kills, while the team stayed up, aborted a Rumble media element (`AbortError`) before the binary patch.

The shipped `libxul.so` is 166126864 bytes. The int32 `10` for this pref is at file offset 165164148 (`0x9d83474`). After the patch the bytes are `00 00 00 00`. Revert by writing `0a 00 00 00` back at that offset. Do not patch the other `10` at 165165392. There is no full-file backup. The source default is the `XP_HAIKU` block in `browser/app/profile/firefox.js`, inside the riscv64 patch. A `./mach build -j3` is hours. Do not start one to replace this one integer.

`file:///boot/home/nf/slow.html` then ran a 15 second loop and the tab title was `SCRIPT-LIVED`.

### H.264, AAC, and VP9

`MOZ_FFMPEG=1`. `MOZ_FFVPX_AUDIOONLY=1`, because Firefox's ffvpx configure sets audio-only for every CPU that is not x86_64 or aarch64. Video H.264 comes from system libavcodec. VP9 comes from the linked `libvpx.so.12`. Audio is cubeb through Haiku `BSoundPlayer`.

Haiku ffmpeg 4.3 libs are installed under `/boot/home/nf/lib`, not under `%A/lib`:

- `libavcodec.so.58` -> `libavcodec.so.58.91.100`
- `libavutil.so.56` -> `libavutil.so.56.51.100`
- `libavformat.so.58` -> `libavformat.so.58.45.100`
- `libswresample.so.3` -> `libswresample.so.3.7.100`
- `libswscale.so.5` -> `libswscale.so.5.7.100`

`FFmpegRuntimeLinker` searches sonames `.62` down through `.58`. It accepts 58. The link result is cached for the process, so a newly copied library needs a new process. With `LIBRARY_PATH` set as above, the parent decoded H.264. Do not copy the 11 MB codec into system directories unless a child process fails to load it.

`media.mp4.enabled`, `media.webm.enabled`, and `media.mediasource.enabled` default true. `media.hls.enabled` is Android-only. Desktop Chrome also lacks native HLS. Rumble's web player feeds HLS fragmented MP4 through Media Source. yt-dlp's Rumble extractor reads those HLS playlists.

`media.autoplay.default` is 0 in `/boot/home/nf/profile/user.js` and in `/boot/home/nf/profile-mse/user.js`. The local tests played without a click. Rumble still showed a play triangle.

A remote sample, `https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerJoyrides.mp4`, returned HTTP 403 `application/xml` from the board. Firefox then said `SRC_NOT_SUPPORTED`. That URL is a bad test, not a MIME bug. `fetch()` of a `file://` video from a `file://` page also fails with `NetworkError`. A `<video src>` of the same file works. The Media Source test inlines the bytes for that reason. The generator and page are under `/tmp/nf-vid/` on the laptop (`mse2.html`, `h264-frag.mp4`). The page on the board is `/boot/home/nf/vid/mse2.html`.

## Emblem

`tools/make_emblem_v5.py` wraps `art/earth/earth.png` on a sphere and draws the W in Liberation Serif Bold, so the letter is not generated as text. Outputs:

- `art/emblem/emblem_still.png` and `art/emblem/emblem.gif`, 32 frames at 80 ms, for the Classic toolbar.
- `art/emblem/globe.gif`, the same turning Earth without the W, for the modern toolbar.
- `art/throbber/throbber_192.gif` and `throbber_48.gif`.

The Qt shell compiles. View > Webscape globe shows or hides the small globe. `QSettings` key `globe`, default on. It spins only while a page loads. The Classic bar always uses the big emblem. This chrome is not in the Firefox binary yet.

## Executable, 2026-11-30

The release asset is `netfarer-riscv64-2026-11-30.tar.gz`, published at https://github.com/spacemonkeyboom/Webscape-Netfarer/releases/tag/netfarer-riscv64-2026-11-30. It is not a file in git. SHA-256 `d116ebd6e86736d6b9f323ef9de6fee8f0468129d6b6d60ca4364b2113026dd1`. The uploaded size is 131361338 bytes. It was streamed from `/boot/home/netfarer_v1/netfarer_bundle_v1` on the Orange Pi RV. It contains `netfarer/`, `lib/`, `fonts/`, `mmapfix.so`, `mmapfix.c`, `run.sh`, and `profile-template/user.js`. It does not contain profiles, caches, logs, or screenshots. `libxul.so` inside it is 166126864 bytes, and offset 165164148 is `00 00 00 00`. Offset 165165392 is still `0a 00 00 00`. `lib/` is the directory the running browser searched, so it includes the FFmpeg 4.3 libraries and the other libraries that were beside them. `profile-template/user.js` turns AV1 off and does not turn WebM off.

Unpack and launch instructions are in `firefox/RISCV64-BINARY.md`.

## Next step after a board reset

The reset keeps the patched `libxul.so`, the ffmpeg libs, both profiles, and `/boot/home/nf/vid/`. Check the four bytes at offset 165164148 are still `00 00 00 00`. Do not click the Network window. Its Disable button drops Wi-Fi.

The next piece of work is hardware acceleration, and the video has to be watchable. Netfarer stays out of Beacon until that is true. Beacon always ships WebPositive. Once Netfarer is integrated, Netfarer is the default browser and WebPositive stays installed. Integration is that watchable hardware decode. After that, the full themed and branded Firefox window: Classic theme, full icons, and the small Webscape globe on the modern bar. That themed build is the daily driver. Renku-Dock is later, and it is a Beacon package, not part of this executable. Disclose machine assistance. Do not tick a "not a robot" box.

The JH7110 decoder is Chips&Media Wave511, H.264 and H.265 only, not VP9 and not AV1. Vendor device tree `starfive,vdec` at `0x130a0000`, interrupt 13, clocks named WAVE511. JPEG is CODAJ12 at `0x13090000`. The H.265 encoder is Wave420L at `0x130b0000` and is not needed for playback. The posted YouTube picture was software WebM/VP9, which this block cannot decode. A hardware path has to make YouTube offer H.264 and decode that stream. The Beacon tree has a read-only Wave511 probe (`wave511_jh7110`) that logs the SYSCRG clock and reset words and does not decode. It is not in an image and has not been booted. Mesa on the board is softpipe, so the BXE-4-32 GPU is not accelerating video either. Linux has a vendor `vdec` module plus OpenMAX, and a mainline `wave5` V4L2 driver. Haiku has neither.

Bring the driver up on the Orange Pi RV. The VisionFive 2 is the same JH7110 and the same `0x130a0000` block, so it gets a retest, not a second driver. The VisionFive 2 Lite is the JH7110S: the vendor tree includes the VF2 decoder node and does not delete it, the CPU max is 1.25 GHz, and the VCE clock rate has to be measured rather than copied from the RV. The video driver must not touch GPIO62, because on the Lite that pin is the USB switch. Vendor U-Boot leaves `vpu_dec` disabled on all three; the Linux VF2 board file is what sets it okay. The board-by-board list is `haiku/docs/beacon/VIDEO.md` in the Beacon tree.
