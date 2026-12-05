# Netfarer patches on Firefox 160.0.1

Apply in this order on `firefox-160.0.1.source.tar.xz`, after the HaikuPorts
patchsets named in [PROVENANCE.md](PROVENANCE.md). All patches here change
Mozilla files and are under the MPL 2.0, like the files they change.

| Order | File | What | In which build |
|---|---|---|---|
| 1 | `patches/beacon-firefox-160.0.1-riscv64.patch` | riscv64 Haiku portability: xptcall, JIT icache flush, wasm signal context, platform string, JIT mmap hint (null on Haiku), `XP_HAIKU` default `dom.max_script_run_time` 0 | all |
| 2 | `patches/beacon-netfarer-branding.patch` (`git apply`, has binary PNGs) | Webscape Netfarer names, icons, Mozilla services off | all |
| 3 | `patches/beacon-present-0001-haiku-swgl-native-compositor.patch` | New `RenderCompositorHaikuSWGL`: Haiku native compositor for software WebRender, YUV video conversion in helper threads (no SwComposite thread). Opt-in `NETFARER_COMPOSITOR=haiku` | Netfarer 0.2 |
| 4 | `patches/beacon-present-0002-haiku-present-onecopy-flush.patch` | `widget/haiku/HaikuWindowBuffer`: present from the back bitmap (`NETFARER_PRESENT_ONECOPY=1`) and optional `Flush()` instead of `Sync()` (`NETFARER_PRESENT_FLUSH=1`) | Netfarer 0.2 |
| draft | `retro/stage2/netfarer-retro-stage2.patch` | Built-in retro interface with View > Retro Interface. Dry-run applies on pristine 160.0.1 files; **not built, not tested** | none yet |

Patches 3 and 4 do nothing unless their environment variable is set. The
Netfarer 0.2 launcher sets `NETFARER_COMPOSITOR=haiku` and
`NETFARER_PRESENT_ONECOPY=1` (file `netfarer.env` in the bundle).

The 0.2 `libxul.so` was built (`./mach build -j2`) from a tree with patches
1-4, stripped with `llvm-strip`, the `.comment` section of the earlier libxul
copied in (Haiku's runtime_loader reads the GCC version from it; without it
`libbe.so` is not found), and the compiled default of `dom.max_script_run_time`
set to 0 in the binary (the `firefox.js` default lives in `omni.ja`, and the
bundle's `omni.ja` is from the 2026-11-27 build).

### Netfarer 0.2 performance patches (apply after patches 1-4)

5. `beacon-perf-0001-haiku-present-defaults-on.patch`: the Haiku compositor and one-copy
   present are on by default (`NETFARER_COMPOSITOR=old` / `NETFARER_PRESENT_ONECOPY=0` turn
   them off), so `netfarer.env` is no longer needed.
6. `beacon-perf-0002-haiku-riscv64-jit-extension-probe.patch`: on Haiku the riscv64 JIT now
   detects Zba/Zbb with a one-time SIGILL probe (it only asked Linux before).
   `RISCV_EXT=rv64g` disables the extensions; `NETFARER_JIT_INFO=1` prints what was found.
7. `beacon-perf-0003-haiku-quit-keeps-bapplication.patch`: fixes the crash on quit
   ("You need to have a valid app_server connection first!"): the BApplication now lives until
   Gecko's own shutdown ends.

The final 0.2 `libxul.so` is built with patches 1-7 and stripped with
`llvm-strip --strip-all --keep-section=.comment` (the `.comment` copy step above is then not
needed). App-wide prefs that cap disk use: [prefs/netfarer-haiku.js](prefs/netfarer-haiku.js).

### Netfarer 0.2-2 to 0.2-4: JIT fixes and the video overlay (apply after patches 1-7)

| Order | File | What | In which build |
|---|---|---|---|
| 8 | `patches/beacon-ion-0001-riscv64-bytewise-unaligned.patch` | riscv64 JIT: loads that may be misaligned are done byte by byte. The U74 has no hardware misaligned access; each one trapped to OpenSBI (about 500-700 ns) | Netfarer 0.2-2 and later |
| 9 | `patches/beacon-ion-0002-haiku-shell-netfarer-signature.patch` | "Make default browser" on Haiku uses the signature of the launcher we ship (`application/x-vnd.Beacon-Netfarer`) instead of the unshipped `x-vnd.firefox-launcher` | Netfarer 0.2-2 and later |
| 10 | `patches/beacon-ion-0003-riscv64-unaligned-helpers-bytewise.patch` | The remaining JIT helpers (string compare, non-atom keys, `DataView` at odd offsets) also avoid misaligned loads: 4-20x faster on the board | Netfarer 0.2-2 and later |
| 11 | `patches/beacon-ion-0004-riscv64-label-chain-no-quadratic.patch` | Jumps to a not-yet-bound label used the short form and re-walked the whole chain each time, so compiling big scripts became quadratic. Now the long form is used once the chain head is out of range. YouTube watch page 234-254 s to about 45 s | Netfarer 0.2-2 and later |
| 12 | `patches/beacon-overlay-0002-netfarer-video-overlay-v3.patch` | Video frames go to the JH7110 display controller's overlay plane through Beacon's `dc8200_overlay` driver (version 2), under the window with a colour key; WebRender stops repainting the video area (window updates during playback 27 to 2 per second). On by default via the launcher (`NETFARER_VIDEO_OVERLAY=0` turns it off); without the driver, video is drawn in the window | Netfarer 0.2-2 and later |

The 0.2-4 `libxul.so` (sha256 `f725b808d252da690c034ec98e24a038778c12a0979f4328ec3d62d7525ac111`)
is built with patches 1-12. 0.2-3 and 0.2-4 change only packaging (uBlock Origin's button in
the Extensions menu via `tools/release/src/policies.json`; the Netfarer icon on the browser
binaries so Deskbar shows it for the running app).

The retro interface needs no rebuild. Version 2 (bigger 1997 toolbar, Grok icon set, Firefox 160
fixes) is in [retro/v2/](retro/v2/); stage 1 stays in [retro/](retro/) (profile CSS,
optional JS via a two-file autoconfig stub).

FFmpeg changes are in [../ffmpeg/](../ffmpeg/).
