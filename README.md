# Webscape Netfarer

<p align="center"><img src="art/throbber/throbber_192.gif" alt="The animated Netfarer emblem: a W over a turning Earth, with comets" width="160"></p>

**Webscape Netfarer** is a web browser based on Mozilla Firefox, made for the
[Beacon](https://github.com/spacemonkeyboom/Beacon-OS) operating system (a Haiku-compatible
OS for RISC-V boards and other hardware). It is **not tied to Beacon**: the patches, build notes
and artwork here are meant to be usable by any Haiku-family distribution, or anyone else who
wants a classic-styled Firefox fork.

> Based on Mozilla Firefox; not affiliated with or endorsed by Mozilla.
> Not affiliated with Netscape. All artwork is AI-generated with Grok (xAI).

## Status (November 2026): early work, not usable yet

| Part | State |
|---|---|
| Firefox 160.0.1 cross-build for riscv64 Haiku/Beacon | `mach configure` passes; first full compile in progress |
| riscv64 portability patch | 4 fixes (xptcall build, JIT instruction-cache flush, wasm signal context, platform string) |
| Netfarer branding (names, icons, Mozilla services off) | done as a patch (`firefox/patches/beacon-netfarer-branding.patch`, generator in `firefox/branding/`); a sweep of leftover "Firefox" strings is still to do |
| Classic UI + animated W emblem throbber, Classic/Compact switch | planned after it runs |
| Qt shell prototype (`qt-shell/`) | runs on Beacon with Qt 5 and Qt 6; UI preview only, no web engine |

There is no binary to download yet.

## What's here

- `firefox/`: the build recipe notes for riscv64 Haiku (`BUILD.md`, `mozconfig_riscv64`,
  `PROVENANCE.md`, `STATUS.md`) and `patches/`, applied on top of Firefox 160.0.1 with the
  Haiku platform patchset from HaikuPorts (see `PROVENANCE.md` for the exact revision; that
  patchset is not redistributed here).
- `art/`: the Netfarer emblem, the animated throbber (Earth turning under the W, with comets)
  and the toolbar icons, plus `CREDITS-log.txt` with how each was made.
- `qt-shell/`: the original Qt widgets prototype of the Netfarer interface, with the Classic
  and Compact layouts (Compact is the default; View > Classic switches and is remembered).
- `docs/`: the design notes and UI mockups. The mockups predate the decision to base Netfarer
  on Firefox, so they still mention Qt WebEngine.

## Planned features

- **Classic and Compact interfaces**, switchable at any time, as in the Qt prototype.
- **Animated W emblem** in the toolbar while pages load, like browsers of the 1990s.
- Mozilla's online services off by default: telemetry, studies, crash reporting, the updater,
  Pocket, sponsored content and Sync. Add-ons from Mozilla's add-on site still work.
- Tracks Firefox ESR for security updates.

## Licenses

- Our own code, build notes, scripts and artwork: [MIT](LICENSE).
- Patches that change Mozilla source files are under the
  [Mozilla Public License 2.0](https://mozilla.org/MPL/2.0/), the same as the files they modify.
- Firefox and the Firefox logo are trademarks of the Mozilla Foundation and are not used here.

## Using it in your own distribution

You're welcome to. Please keep the "not affiliated" lines in the About window, and don't use
Mozilla's trademarks in your build. If you fix something, a pull request is appreciated.
