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

// WebGL contexts as OpenGL ES through EGL (with MOZ_WEBGL_FORCE_EGL from
// netfarer.env). Read once at startup. With an older Mesa that has no ES
// configs, Firefox falls back to desktop GL as before.
pref("gfx.egl.prefer-gles.enabled", true);

// Netfarer 0.2-7: lighter first launch. A new profile used to spend minutes
// of CPU and SD-card writes on background work before pages could load:
// experiment/study downloads, ML and AI features, search telemetry
// categorization, Quick Suggest data, scheduled backups and system add-on
// updates. New-tab feeds, Suggest, onboarding and AI are switched off in
// distribution/policies.json (unlocked). Security data (OneCRL, CRLite,
// intermediate certificates) stays on.
pref("app.normandy.enabled", false);
pref("app.shield.optoutstudies.enabled", false);
pref("nimbus.rollouts.enabled", false);
pref("browser.ml.enable", false);
pref("browser.ml.chat.enabled", false);
pref("browser.search.serpEventTelemetryCategorization.enabled", false);
pref("browser.urlbar.quicksuggest.enabled", false);
pref("browser.backup.scheduled.enabled", false);
pref("extensions.systemAddon.update.enabled", false);
pref("extensions.getAddons.cache.enabled", false);
pref("datareporting.usage.uploadEnabled", false);
