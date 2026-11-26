# Provenance: Firefox 160.0.1 cross-build for Beacon riscv64 (2026-11-26)

- Source: https://ftp.mozilla.org/pub/firefox/releases/160.0.1/source/firefox-160.0.1.source.tar.xz
  sha256 7b9d95ddf24f7bbf5d0d05698bc02a66dac1eca438f80e093c5c76af7648b06d (matches the
  HaikuPorts recipe). Licence: MPL-2.0 (plus third-party licences in the tree).
- Patches applied (patch -p1, in order), used as data from HaikuPorts commit
  5354c053c4ea03578a7fd5b57a097b725baa7394 (~/beacon/refs/haikuports-qt6-2026-11-25/hp/www-client/firefox):
  patches/firefox-160.0.1.patchset, patches/firefox_launcher-160.0.1.patchset (MPL-2.0 like the files they change).
- notes/fix-checksums.py: clears the per-file .cargo-checksum.json entries of the six
  vendored crates the patchset edits (glslopt, iana-time-zone-haiku, mtu, quinn-udp,
  xshell-venv; lmdb-rkv-sys only gets a .rustfmt.toml and has no checksum file). Recipe
  PATCH() does this for all crates.
- notes/beacon-firefox-160.0.1-riscv64.patch: Beacon's own changes, MPL-2.0 (same
  licence as the files changed). Contents: navigator.platform / oscpu report
  "Haiku riscv64" on riscv64 (patchset hardcodes "Haiku x86_64"); xptcall riscv64 sources enabled for OS_ARCH Haiku; SpiderMonkey riscv64 FlushICache uses Haiku clear_caches(B_INVALIDATE_ICACHE) (kernel does fence.i + SBI remote fence.i).
- notes/mozconfig_riscv64: derived from HaikuPorts additional-files/mozconfig_native;
  official branding removed (browser/branding/unofficial, app name beaconfox).
- Tools: cbindgen 0.29.4 (crates.io, cargo install --locked, ~/beacon/firefox/tools);
  host clang/lld 19 (Debian); Rust 1.100.0 "beacon" toolchain (~/beacon/rust).
- Nothing contributed upstream.
