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
  "Haiku riscv64" on riscv64 (patchset hardcodes "Haiku x86_64"); xptcall riscv64 sources enabled for OS_ARCH Haiku; SpiderMonkey riscv64 FlushICache uses Haiku clear_caches(B_INVALIDATE_ICACHE) (kernel does fence.i + SBI remote fence.i); wasm signal handler reads the Haiku riscv64 vregs (pc, x[0]=ra, x[1]=sp, x[7]=s0), layout checked against the Beacon kernel's arch_thread.cpp.
- notes/mozconfig_riscv64: derived from HaikuPorts additional-files/mozconfig_native;
  official branding removed (browser/branding/unofficial, app name beaconfox).
- notes/beacon-netfarer-branding.patch (apply after the riscv64 patch, with `git apply`
  because it has binary PNGs): Webscape Netfarer, Beacon's Firefox fork. MPL-2.0 for the
  changed Mozilla files (browser/moz.configure: BEACON_NETFARER implies vendor "Beacon
  Project" and profile "Netfarer"; netwerk/protocol/http: "Netfarer/0.1" UA token after
  "Firefox/160.0") and for the text files of the new browser/branding/netfarer, which
  are derived from browser/branding/unofficial and keep its MPL headers (brand
  names, About-dialog disclaimer "Based on Mozilla Firefox; not affiliated with or
  endorsed by Mozilla.", default prefs turning Mozilla services off).
  Icons and About logos: cut and scaled from frame 0 of ~/beacon/netfarer/art/anim_v4/
  throbber_192.gif (Grok-made, see ~/beacon/netfarer/art/credit_log.txt) by
  notes/netfarer/make-branding.py (MIT). No Mozilla or Netscape artwork or logos;
  the wordmark SVGs are plain text "Webscape Netfarer". Generator inputs in notes/netfarer/.
- notes/mozconfig_netfarer_riscv64: mozconfig_riscv64 plus the Netfarer identity
  (app name netfarer, basename Netfarer, remoting name netfarer, BEACON_NETFARER=1,
  --with-branding=browser/branding/netfarer).
- Tools: cbindgen 0.29.4 (crates.io, cargo install --locked, ~/beacon/firefox/tools);
  host clang/lld 19 (Debian); Rust 1.100.0 "beacon" toolchain (~/beacon/rust).
- Nothing contributed upstream.
