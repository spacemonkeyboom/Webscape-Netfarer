# Status 2026-11-30

Netfarer 160.0.1 runs on the Orange Pi RV (StarFive JH7110, 8 GiB). The window title was "YouTube — Webscape Netfarer", the address bar showed `www.youtube.com`, and the status line was transferring fonts. Video images were still placeholders. Screenshot: `docs/rv-hdmi-2026-11-30.png`, captured with the board's `screenshot` command.

`./netfarer --version` prints `Beacon Project Netfarer 160.0.1`. `run.sh shot` fails: headless mode is not supported on this platform.

The first GUI launch died with SIGILL inside `nsXPConnect::InitJSContext`. That is SpiderMonkey's crash trap. The reason string was `js::jit::InitializeJit() failed`. `InitProcessExecutableMemory` reserves about 2 GiB at a 46-bit hint. Haiku's mmap returns EFAULT for a hint at or above `0x8000000000` (above Sv39) instead of picking another address. A null hint of the same size succeeds.

The binary on the board was not rebuilt. `firefox/mmapfix.c` is the preload that retries a failed non-MAP_FIXED mmap with a null hint. The patch now makes `ComputeRandomAllocationAddress` return nullptr on Haiku, as OpenBSD already does.

# Status 2026-11-26 16:35
- configure: PASSES (configure_v2.log). Target riscv64-unknown-haiku, toolkit haiku (cairo-haiku),
  JIT on (JS_CODEGEN_RISCV64=1), jemalloc on, webrtc off, unofficial branding, app name beaconfox.
- build_v1: `mach build -j3 --keep-going` started 14:00 (nohup), log ../build_v1.log (trimmed: mach
  limits output when it detects an AI agent) and full log obj_v1/.mozbuild/logs/build/build_log_20261126_140051.log.
  No errors at 2.5 h; about 189 of ~518 source dirs compiled.
- Edited after configure: xpcom/reflect/xptcall/md/unix/moz.build (riscv64 for Haiku). The running build
  does not see it; run `./mach build -j3` once more after build_v1 ends (it regenerates the backend).
- Check: grep -nE ': error|error\[E|Error [0-9]' obj_v1/.mozbuild/logs/build/build_log_20261126_140051.log | head
