# Status 2026-11-26 16:35
- configure: PASSES (configure_v2.log). Target riscv64-unknown-haiku, toolkit haiku (cairo-haiku),
  JIT on (JS_CODEGEN_RISCV64=1), jemalloc on, webrtc off, unofficial branding, app name beaconfox.
- build_v1: `mach build -j3 --keep-going` started 14:00 (nohup), log ../build_v1.log (trimmed: mach
  limits output when it detects an AI agent) and full log obj_v1/.mozbuild/logs/build/build_log_20261126_140051.log.
  No errors at 2.5 h; about 189 of ~518 source dirs compiled.
- Edited after configure: xpcom/reflect/xptcall/md/unix/moz.build (riscv64 for Haiku). The running build
  does not see it; run `./mach build -j3` once more after build_v1 ends (it regenerates the backend).
- Check: grep -nE ': error|error\[E|Error [0-9]' obj_v1/.mozbuild/logs/build/build_log_20261126_140051.log | head
