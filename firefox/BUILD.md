# Firefox 160.0.1 for Beacon riscv64: cross-build from Linux x86_64

    cd ~/beacon/firefox/ff160
    tar xJf dl/firefox-160.0.1.source.tar.xz -C src && cd src/firefox-160.0.1
    patch -p1 < $HP/patches/firefox-160.0.1.patchset
    patch -p1 < $HP/patches/firefox_launcher-160.0.1.patchset
    patch -p1 < ../../notes/beacon-firefox-160.0.1-riscv64.patch
    git apply ../../notes/beacon-netfarer-branding.patch   # Netfarer (binary PNGs; no repo needed)
    python3 -I ../../notes/fix-checksums.py . glslopt iana-time-zone-haiku mtu quinn-udp xshell-venv
    export PATH=$HOME/.cargo/bin:$HOME/beacon/firefox/tools/bin:$PATH
    export MOZCONFIG=$HOME/beacon/firefox/ff160/notes/mozconfig_netfarer_riscv64
    export MOZBUILD_STATE_PATH=$HOME/beacon/firefox/ff160/mozbuild CARGO_NET_OFFLINE=true
    ./mach configure && ./mach build -j3

Toolchain: host clang 19 + lld 19 with --target=riscv64-unknown-haiku
--sysroot=~/beacon/qt5/sysroot --gcc-toolchain=<haiku cross-tools-riscv64>
(clang's Haiku driver already handles riscv64; gcc 13 libstdc++ is picked up).
libclang for bindgen: ~/beacon/firefox/tools/llvm19/lib (symlinks libclang.so ->
/usr/lib/llvm-19/lib/libclang-19.so.1 and clang/ -> resource dir; Debian ships no
unversioned libclang.so without libclang-19-dev). lld >= 21 (recipe) is not needed for configure.

Netfarer: Mozilla services are off through default prefs in
browser/branding/netfarer/pref/firefox-branding.js. Turning MOZ_NORMANDY,
MOZ_SERVICES_HEALTHREPORT or MOZ_SERVICES_SYNC off at build time changes mozilla-config.h
and forces a full C++ rebuild, so the mozconfig keeps those lines commented until a clean
rebuild. Switching obj_v1 from mozconfig_riscv64 to mozconfig_netfarer_riscv64 changes no
mozilla-config.h define (checked against obj_cfgtest_v2), so it is an incremental rebuild.
Never start a Claude Code session inside src/firefox-160.0.1 (it ships .claude settings).
