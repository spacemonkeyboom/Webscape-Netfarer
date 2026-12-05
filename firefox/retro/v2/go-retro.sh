#!/bin/sh
# Netfarer RETRO interface launcher (2026-12-04, nf-retro_v2: bigger 1997 toolbar, Firefox 160 fixes).
# Usage: sh go-retro.sh [url]     (this folder copied to /boot/home/nf/retro)
# Separate profile /boot/home/nf/retro-profile; the normal nf-profile is untouched.
D=/boot/home/nf
R=$D/retro
P=$D/retro-profile
export LIBRARY_PATH=$D/lib:$D/netfarer:%A/lib:/boot/system/lib
export FONTCONFIG_FILE=$D/fonts/fonts.conf FONTCONFIG_PATH=$D/fonts
export LD_PRELOAD=$D/mmapfix.so
export MOZ_CRASHREPORTER_DISABLE=1 MOZ_DISABLE_AUTO_SAFE_MODE=1
mkdir -p $P/chrome/images
cp $R/profile/user.js $P/user.js
cp $R/profile/chrome/userChrome.css $R/profile/chrome/nf-retro.uc.js $P/chrome/
cp $R/profile/chrome/images/*.png $P/chrome/images/
[ -f $P/xulstore.json ] || cp $R/profile/xulstore.json $P/xulstore.json
# personal-toolbar links (Beacon News, Haiku, RISC-V, Software): new profile only
[ -f $P/places.sqlite ] || cp $R/profile/bookmarks.html $P/bookmarks.html
# Optional JS layer: two small autoconfig files in the app folder. They do
# nothing unless a profile sets netfarer.retro.enabled. CSS only: NF_NOJS=1
if [ -z "$NF_NOJS" ]; then
  mkdir -p $D/netfarer/defaults/pref
  cp $R/app/defaults/pref/nf-retro-autoconfig.js $D/netfarer/defaults/pref/
  cp $R/app/nf-retro.cfg $D/netfarer/
fi
cd $D/netfarer
./netfarer --no-remote --profile $P "${1:-file://$R/page/welcome.html}" > $R/run.log 2>&1 &
echo started
