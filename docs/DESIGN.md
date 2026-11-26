# Webscape Netfarer — design (approved by the user 2026-11-25)

Beacon's own browser, a lark for the distro: late-1990s look with tabs,
blue colour scheme (Beacon navy #003262), Chromium engine via Qt 6 WebEngine
(prototype the shell on Qt 5 widgets meanwhile). Not affiliated with Netscape:
no Netscape name, N logo, meteor art, icons or "Navigator"; say so in About.

## Classic mode (View > Classic) — mockup/netfarer_mockup_v1.png
Haiku window tab; menu bar (File Edit View Go Bookmarks Tools Window Help);
big labelled toolbar with Grok icons (Back Forward Reload Home Search
Netfarer Print Security Stop) + animated emblem at right (art/anim_v3);
Bookmarks + Location row (padlock); tabs under it (W favicon, ×, new-tab);
page; status bar (padlock, progress meter, "Document: Done").

## Compact mode (DEFAULT, user 2026-11-25) — mockup/netfarer_mockup_compact_v1.png
Chromium style: tabs on top (navy strip), one slim row: back/forward/reload/
home, rounded address bar with the mini emblem (spins while loading) at its
end, ⋮ menu button holding the full menu; no status bar, Chrome-style status
bubble bottom-left. Switch to Classic from the ⋮ menu (View > Classic); the choice is remembered.

## Emblem animation — art/anim_v3 (tools/make_throbber_v3.py)
W over Earth's horizon (Grok), coloured comets (violet/cyan/gold/pink/lilac)
with glitter, ONE comet crosses in front of the W, tinted twinkling stars,
atmosphere pulse, glint across the W; 32 frames x 80 ms. User: "good enough".

## Art
All art by Grok (art/v1/sheet.png, log art/credit_log.txt); scripts only
cut, tint, scale and move it.
