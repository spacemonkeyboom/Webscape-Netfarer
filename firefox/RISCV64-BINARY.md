# riscv64 executable, 2026-11-30

This is the build that played YouTube on an Orange Pi RV (StarFive JH7110, Haiku riscv64). Mozilla requires a modified Firefox to be rebranded, so the application is Webscape Netfarer and does not use the Firefox name or logos. We hope other projects can make use of this code and this executable.

Video plays. It is very slow, and it is unusable for watching until hardware acceleration is done. That work is next. This is not the themed daily-driver build.

## What is in the archive

The release asset `netfarer-riscv64-2026-11-30.tar.gz` contains:

- `netfarer/`, the Firefox 160.0.1 application. `libxul.so` has one data change: the content-script watchdog default at file offset 165164148 is 0 instead of 10. A source rebuild is still required for a clean binary. The source change is the `XP_HAIKU` block in `browser/app/profile/firefox.js`, inside `firefox/patches/beacon-firefox-160.0.1-riscv64.patch`.
- `lib/`, the library directory the running browser searched. H.264 comes from FFmpeg 4.3 (`libavcodec.so.58` and the libraries it needs). The same directory also has the other libraries that were beside those on the board, including `libvpx.so.12`.
- `fonts/` and `mmapfix.so`. Without `mmapfix.so` the first window dies with SIGILL because Haiku rejects the JIT's high address hint.
- `profile-template/user.js`. AV1 is off. With AV1 on, YouTube stayed on a black advertisement and never drew a frame.

## Run it

On a Haiku-family riscv64 system, unpack it under `/boot/home/nf` and start it with the same environment `run.sh` sets:

```
D=/boot/home/nf
mkdir -p $D/profile
cp $D/profile-template/user.js $D/profile/
export LIBRARY_PATH=$D/lib:$D/netfarer:%A/lib:/boot/system/lib
export FONTCONFIG_FILE=$D/fonts/fonts.conf FONTCONFIG_PATH=$D/fonts
export LD_PRELOAD=$D/mmapfix.so
export MOZ_CRASHREPORTER_DISABLE=1 MOZ_DISABLE_AUTO_SAFE_MODE=1
cd $D/netfarer
./netfarer --no-remote --profile $D/profile
```

`LIBRARY_PATH` replaces Haiku's library search. The video libraries are found only when that variable includes `$D/lib`.
