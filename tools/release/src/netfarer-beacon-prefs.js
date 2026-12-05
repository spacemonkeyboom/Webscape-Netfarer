// SPDX-License-Identifier: MIT
// Webscape Netfarer for Beacon / Haiku riscv64: application default prefs.
// Lives in <app>/netfarer/defaults/pref/, so every profile gets these defaults;
// a user can still change any of them in about:config.
// These are the prefs the 2026-12-04 Orange Pi RV runs used (there in user.js).

// Slow CPU: do not kill long-running page scripts (YouTube player, ad scripts).
// libxul's compiled default is patched to 0 as well.
pref("dom.max_script_run_time", 0);
pref("media.autoplay.default", 0);
pref("browser.sessionstore.resume_from_crash", false);
pref("browser.startup.page", 0);
pref("network.http.http3.enable", false);

// Video. The JH7110 Wave511 decodes H.264 only. AV1 left YouTube on a black ad;
// VP9 through Media Source would stay in software, so YouTube is steered to H.264.
// Plain WebM files stay enabled (media.webm.enabled is not touched).
pref("media.av1.enabled", false);
pref("media.av1.use-dav1d", false);
pref("media.ffmpeg.enabled", true);
pref("media.mediasource.vp9.enabled", false);
pref("media.hardware-video-decoding.force-enabled", true);

// The Beacon 0.5.x image has a fixed 1.4 GiB boot partition; no disk cache.
pref("browser.cache.disk.enable", false);

// Beacon sets Netfarer as the default browser itself (first-login script), so
// do not ask on every start.
pref("browser.shell.checkDefaultBrowser", false);
