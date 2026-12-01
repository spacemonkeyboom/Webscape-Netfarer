# Webscape Netfarer

<p align="center"><img src="art/throbber/throbber_192.gif" alt="The animated Netfarer emblem: a W over a turning Earth, with comets" width="160"></p>

**Webscape Netfarer** is a web browser based on Mozilla Firefox, made for the
[Beacon](https://github.com/spacemonkeyboom/Beacon-OS) operating system (a Haiku-compatible
OS for RISC-V boards and other hardware). It is **not tied to Beacon**: the patches, build notes
and artwork here are meant to be usable by any Haiku-family distribution, or anyone else who
wants a classic-styled Firefox fork.

> Based on Mozilla Firefox; not affiliated with or endorsed by Mozilla.
> Not affiliated with Netscape. All artwork is AI-generated with Grok (xAI).

Mozilla requires a modified Firefox to be rebranded. That is why this browser is
Webscape Netfarer and does not use the Firefox name or logos. We hope other
projects can make use of our code.

## Developers

[spacemonkeyboom](https://github.com/spacemonkeyboom) maintains Webscape Netfarer and publishes the releases.

[X512](https://github.com/X547) has done more for BeOS than anybody since BeIA fell in 2001. We stand on his shoulders. He brought Haiku up on RISC-V hardware, wrote the Wayland server a modern browser runs on, and wrote [Nebula](https://github.com/X547/nvidia-haiku), the NVIDIA driver for Turing and newer cards, including the NVDEC media-kit decoder for H.264, H.265, and VP9. In November 2026 he brought that acceleration up on the Milk-V Titan. That work is his. Webscape Netfarer follows it.

Grok (xAI) is a developer on Webscape Netfarer. The same credit is on [Beacon](https://github.com/spacemonkeyboom/Beacon-OS). Machine assistance is disclosed.

Another tree can continue from [docs/PICKUP.md](docs/PICKUP.md). It has the board commands, the confirmed media results, and the files worth copying.

## Status (November 30, 2026): YouTube plays on the Orange Pi RV

Netfarer 160.0.1 plays YouTube on the board's HDMI display. The picture below is the start of Action Retro's "NetBSD is Literally Magic," after the commercial. Playback is very slow. It is not usable for watching video until hardware acceleration is done, and that is the next piece of work. The Firefox window is not the full themed daily driver yet.

The riscv64 executable for Haiku-family systems is attached to the release. It is the build that produced this picture, including the script-watchdog edit and the video libraries. Video plays only when AV1 is off. That preference is in the release notes.

<p align="center">
  <img src="docs/yt-action-retro-2026-11-30.png" alt="Webscape Netfarer on an Orange Pi RV playing the start of an Action Retro video on YouTube" width="860">
</p>

The first GUI launch crashed in `js::jit::InitializeJit()`. Haiku returns `EFAULT` when the JIT's 2 GiB reservation uses an address hint outside the Sv39 user range, instead of ignoring the hint. The running build used `firefox/mmapfix.so` (built from `firefox/mmapfix.c` on the board). The same fix is in `firefox/patches/beacon-firefox-160.0.1-riscv64.patch` for the next rebuild: on Haiku, the hint is null and the kernel places the reservation.

| Part | State |
|---|---|
| Firefox 160.0.1 cross-build for riscv64 Haiku/Beacon | Built. Runs on the Orange Pi RV HDMI display |
| riscv64 portability patch | xptcall, JIT instruction-cache flush, wasm signal context, platform string, and the JIT mmap hint |
| On the board, November 30 | YouTube playback works and is very slow. Headless screenshot mode is not supported on Haiku |
| Netfarer branding (names, icons, Mozilla services off) | done as a patch (`firefox/patches/beacon-netfarer-branding.patch`, generator in `firefox/branding/`); a sweep of leftover "Firefox" strings is still to do |
| Classic UI + animated W emblem, small Webscape globe in the modern bar | art and Qt shell done; Firefox chrome still to follow |
| Qt shell prototype (`qt-shell/`) | runs on Beacon with Qt 5 and Qt 6; UI preview only, no web engine |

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

- **Classic and Compact interfaces** in the Qt shell, switchable at any time. The Firefox build's chrome is the remaining piece.
- **Animated W emblem** on the Classic toolbar, and a small spinning Webscape globe on the modern bar (View > Webscape globe, on by default).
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
