// Webscape Netfarer defaults for Beacon/Haiku (riscv64 boards with small disks).
// Install as <netfarer dir>/defaults/pref/netfarer-haiku.js (read at startup
// like channel-prefs.js; no omni.ja change). Users can override any of these
// in about:config or user.js. MPL 2.0.

// --- Disk: the board image has a small BFS partition. ---
// HTTP disk cache: fixed 32 MiB instead of "smart size" (up to 1 GiB).
pref("browser.cache.disk.smart_size.enabled", false);
pref("browser.cache.disk.capacity", 32768);
// Site storage (IndexedDB, Cache API, localStorage via QuotaManager): 48 MiB
// in total for all sites. YouTube once filled the board disk.
pref("dom.quotaManager.temporaryStorage.fixedLimit", 49152);
// Media (video) disk cache: 32 MiB instead of 500 MiB.
pref("media.cache_size", 32768);

// --- CPU: less background work on a 4-core 1.5 GHz in-order CPU. ---
// Session store writes every 60 s instead of every 15 s.
pref("browser.sessionstore.interval", 60000);
// No decorative UI animations in the browser chrome.
pref("toolkit.cosmeticAnimations.enabled", false);

// --- Slow-script killer off (same as the XP_HAIKU block in firefox.js and
// the 4-byte libxul patch), so long page scripts on this CPU are not stopped.
pref("dom.max_script_run_time", 0);
