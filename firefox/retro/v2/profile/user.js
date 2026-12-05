// Webscape Netfarer: RETRO interface profile (stage 1 v2, no rebuild).
// Copied into /boot/home/nf/retro-profile/user.js by go-retro.sh on every start.
// The modern interface (the normal nf-profile) does not get this file.

// --- the switch -------------------------------------------------------------
// userChrome.css is wrapped in @media -moz-pref("netfarer.retro.enabled"), so
// flipping this in about:config switches Retro <-> Modern live, no restart.
user_pref("netfarer.retro.enabled", true);
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);

// Firefox 160 "Nova" redesign off for the retro profile: the classic (pre-Nova)
// chrome is what userChrome.css was written and tested against, and it has fewer
// rounded/translucent effects to undo. Modern profile keeps the default.
user_pref("browser.nova.enabled", false);
user_pref("browser.aboutaddons.novaThemesPickerEnabled", false);
// Firefox 160 trust panel (default ON in 160) replaces the classic identity
// padlock with a shield/tracker-count pill that animates. Off: the classic
// #identity-box, which userChrome.css gives the three gold padlocks.
// (The CSS also handles #trust-icon-container if this pref is ignored.)
user_pref("browser.urlbar.trustPanel.featureGate", false);
user_pref("browser.urlbar.trustPanel.breachAlerts", false);
user_pref("browser.touchmode.auto", false);         // 160: never switch to touch density

// --- layout: 1997 toolbars ----------------------------------------------------
// Top row: Back Forward Reload Home Search Print Security Stop  [throbber]
// Row 2:   Bookmarks  Location: [.................................]
// nf-search-button / nf-security-button / nf-throbber-button are created by the
// optional JS (chrome/nf-retro.uc.js); without it CustomizableUI keeps their
// slots reserved and simply shows nothing there.
user_pref("browser.uiCustomization.state", "{\"placements\":{\"widget-overflow-fixed-list\":[],\"unified-extensions-area\":[],\"nav-bar\":[\"back-button\",\"forward-button\",\"stop-reload-button\",\"home-button\",\"nf-search-button\",\"print-button\",\"nf-security-button\",\"bookmarks-menu-button\",\"urlbar-container\",\"nf-throbber-button\",\"unified-extensions-button\"],\"toolbar-menubar\":[\"menubar-items\"],\"TabsToolbar\":[\"tabbrowser-tabs\",\"new-tab-button\"],\"vertical-tabs\":[],\"PersonalToolbar\":[\"personal-bookmarks\"]},\"seen\":[\"save-to-pocket-button\",\"developer-button\",\"screenshot-button\",\"firefox-view-button\",\"alltabs-button\"],\"dirtyAreaCache\":[\"nav-bar\",\"PersonalToolbar\",\"toolbar-menubar\",\"TabsToolbar\",\"vertical-tabs\",\"unified-extensions-area\",\"widget-overflow-fixed-list\"],\"currentVersion\":28,\"newElementCount\":0}");
user_pref("browser.proton.toolbar.version", 99);   // skip the Proton toolbar migration
user_pref("browser.toolbars.bookmarks.visibility", "always");
user_pref("browser.tabs.inTitlebar", 0);            // Haiku draws the (yellow) window tab
user_pref("browser.tabs.firefox-view", false);
user_pref("browser.tabs.tabmanager.enabled", false);
user_pref("sidebar.revamp", false);
user_pref("sidebar.verticalTabs", false);
user_pref("browser.uidensity", 0);
user_pref("browser.compactmode.show", false);
user_pref("extensions.unifiedExtensions.button.always_visible", false);
user_pref("browser.download.autohideButton", true);
user_pref("browser.urlbar.trimURLs", false);        // show https:// like the mockup
user_pref("browser.urlbar.trimHttps", false);
user_pref("browser.theme.toolbar-theme", 1);        // light chrome
user_pref("browser.theme.content-theme", 1);
user_pref("ui.systemUsesDarkTheme", 0);

// --- home: the local retro welcome page ----------------------------------------
user_pref("browser.startup.homepage", "file:///boot/home/nf/retro/page/welcome.html");
user_pref("browser.startup.page", 1);
user_pref("browser.newtabpage.enabled", false);     // blank new tab: cheapest
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("startup.homepage_welcome_url", "");
user_pref("browser.aboutwelcome.enabled", false);

// --- slow CPU, software rendering ---------------------------------------------
user_pref("toolkit.cosmeticAnimations.enabled", false);  // no tab/panel slide animations
user_pref("browser.tabs.hoverPreview.enabled", false);
user_pref("general.smoothScroll", false);
user_pref("browser.tabs.loadBookmarksInBackground", false);

// --- same board basics as nf-vid_v4/profile-user.js ----------------------------
user_pref("dom.max_script_run_time", 0);
user_pref("browser.sessionstore.resume_from_crash", false);
user_pref("network.http.http3.enable", false);
user_pref("media.av1.enabled", false);
user_pref("media.av1.use-dav1d", false);
user_pref("media.ffmpeg.enabled", true);
user_pref("datareporting.policy.firstRunURL", "");
user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);
user_pref("browser.urlbar.formatting.enabled", false);   // plain black URL text
