#!/bin/sh
# SPDX-License-Identifier: MIT
# Webscape Netfarer release builder (Beacon / Haiku riscv64). Re-runnable.
#
#   sh make_release.sh            build bundle/, stage-hpkg/ and dist/
#
# Inputs (override with env):
#   NF_BASE     unpacked test bundle to start from      (nf-rel-inspect)
#   NF_AVCODEC  FFmpeg 4.3 libavcodec with h264_wave511 (ffmpeg-wave511_v3)
#   NF_XUL      libxul.so. Default: the perf build if it exists, otherwise the
#               present-v1b libxul (then the launcher sets the compositor env).
#   NF_RETRO    retro interface stage 1                 (nf-retro_v1)
#   NF_VERSION  release version (0.2), NF_REV package revision (1), NF_TAG git tag (netfarer-0.2)
#
# Previous outputs are moved to old/<name>.<time>/, never deleted.
# Bundle files are hard links to the inputs where unchanged (saves disk);
# nothing here writes into a hard-linked file.
set -e
H=$(cd "$(dirname "$0")" && pwd)
LB=$HOME/beacon/local-build
REPO=$HOME/beacon/netfarer-pub_v1
HT=$HOME/beacon/haiku/generated.riscv64/objects/linux/x86_64/release/tools
FFSRC=$HOME/beacon/firefox/ff160/src/firefox-160.0.1
FFMPEGSRC=$LB/ffmpeg-wave511_v3/src/ffmpeg-4.3

NF_VERSION=${NF_VERSION:-0.2}
NF_REV=${NF_REV:-1}
NF_TAG=${NF_TAG:-netfarer-$NF_VERSION}
FF_VERSION=160.0.1
NF_BASE=${NF_BASE:-$LB/nf-rel-inspect}
NF_AVCODEC=${NF_AVCODEC:-$LB/ffmpeg-wave511_v3/build/libavcodec/libavcodec.so.58}
NF_RETRO=${NF_RETRO:-$LB/nf-retro_v1}
PERF_XUL=$LB/nf-perf_v1/release/libxul.so
PRESENT_XUL=$LB/nf-present_v1/libxul.so.present-v1b
if [ -z "$NF_XUL" ]; then
	if [ -f "$PERF_XUL" ]; then NF_XUL=$PERF_XUL; else NF_XUL=$PRESENT_XUL; fi
fi
for f in "$NF_BASE/netfarer/netfarer" "$NF_AVCODEC" "$NF_XUL" "$NF_RETRO/profile/user.js" \
	"$HT/package/package" "$HT/rc/rc" "$HT/resattr/resattr" "$HT/rm_attrs"; do
	[ -e "$f" ] || { echo "missing input: $f"; exit 1; }
done
# The runtime_loader needs a .comment section in libxul (present-v1 lacked it).
if ! LC_ALL=C grep -aq 'GCC: (' "$NF_XUL"; then
	echo "warning: $NF_XUL has no GCC .comment string; runtime_loader may refuse it"
fi

NAME=netfarer-$NF_VERSION-riscv64
STAMP=$(date +%Y%m%d-%H%M%S)
cd "$H"
for d in bundle stage-hpkg dist; do
	if [ -e "$d" ]; then mkdir -p old; mv "$d" "old/$d.$STAMP"; echo "moved old $d to old/$d.$STAMP"; fi
done

B=$H/bundle/Netfarer
mkdir -p "$B"
cp -al "$NF_BASE/lib" "$NF_BASE/netfarer" "$NF_BASE/fonts" "$NF_BASE/mmapfix.so" "$NF_BASE/mmapfix.c" "$B/"
# Deskbar names a running app after its executable file: call the browser
# binary "Netfarer" (the link in our bundle only; the input stays as it is).
mv "$B/netfarer/netfarer" "$B/netfarer/Netfarer"

# --- FFmpeg: our libavcodec (h264_wave511 + the full software decoders) -------
rm -f "$B/lib/libavcodec.so.58" "$B/lib/libavcodec.so.58.91.100"
cp "$NF_AVCODEC" "$B/lib/libavcodec.so.58"

# --- libxul ----------------------------------------------------------------
rm -f "$B/netfarer/libxul.so"
cp -l "$NF_XUL" "$B/netfarer/libxul.so"
if [ "$NF_XUL" = "$PRESENT_XUL" ]; then
	cat > "$B/netfarer.env" <<'EOF'
# Written by make_release.sh: this libxul (present-v1b) needs the Haiku
# compositor switched on by environment. Set a variable to empty to turn it off.
[ -z "${NETFARER_COMPOSITOR+x}" ] && export NETFARER_COMPOSITOR=haiku
[ -z "${NETFARER_PRESENT_ONECOPY+x}" ] && export NETFARER_PRESENT_ONECOPY=1
EOF
	XULNOTE="present-v1b (compositor via netfarer.env)"
else
	printf '# Written by make_release.sh: this libxul has the compositor defaults built in.\n' > "$B/netfarer.env"
	# Video on the DC8200 overlay plane (needs dc8200_overlay driver version 2;
	# without it Netfarer falls back silently). Off: NETFARER_VIDEO_OVERLAY=0.
	cat >> "$B/netfarer.env" <<'EOF'
[ -z "${NETFARER_VIDEO_OVERLAY+x}" ] && export NETFARER_VIDEO_OVERLAY=1
EOF
	XULNOTE="${NF_XUL_NOTE:-build of 2026-12-04}, sha256 $(sha256sum "$NF_XUL" | cut -d" " -f1) (built-in compositor defaults)"
fi

# --- default prefs (app-wide, not a user profile) --------------------------
cp "$H/src/netfarer-beacon-prefs.js" "$B/netfarer/defaults/pref/netfarer-beacon.js"
cp "$LB/nf-perf_v1/prefs/netfarer-haiku.js" "$B/netfarer/defaults/pref/netfarer-haiku.js"
# uBlock Origin (GPL v3, unmodified, AMO-signed): Firefox installs extensions from
# distribution/ into each new profile. It makes heavy pages (YouTube) much lighter.
mkdir -p "$B/netfarer/distribution/extensions"
cp "$LB/nf-ytperf_v1/dl-amo_v1/ublock_origin-1.77.4.xpi" "$B/netfarer/distribution/extensions/uBlock0@raymondhill.net.xpi"
cp "$H/src/policies.json" "$B/netfarer/distribution/policies.json"

# --- launchers ---------------------------------------------------------------
cp "$H/src/Netfarer" "$H/src/netfarer-retro" "$B/"
chmod 755 "$B/Netfarer" "$B/netfarer-retro"

# --- retro interface, stage 1 (opt-in) -------------------------------------
mkdir -p "$B/retro/profile/chrome/images" "$B/retro/page" "$B/retro/app/defaults/pref"
cp "$NF_RETRO/profile/user.js" "$NF_RETRO/profile/xulstore.json" "$NF_RETRO/profile/bookmarks.html" "$B/retro/profile/"
cp "$NF_RETRO/profile/chrome/userChrome.css" "$NF_RETRO/profile/chrome/nf-retro.uc.js" "$B/retro/profile/chrome/"
cp "$NF_RETRO"/profile/chrome/images/*.png "$B/retro/profile/chrome/images/"
cp "$NF_RETRO/page/welcome.html" "$B/retro/page/"
cp "$NF_RETRO/app/nf-retro.cfg" "$B/retro/app/"
cp "$NF_RETRO/app/defaults/pref/nf-retro-autoconfig.js" "$B/retro/app/defaults/pref/"
cp "$NF_RETRO/NOTES.md" "$B/retro/NOTES.md"

# --- icon ------------------------------------------------------------------
mkdir -p "$B/icons"
for s in 16 32 64 128 256; do cp "$REPO/art/brand_v1/icons/netfarer_$s.png" "$B/icons/"; done
python3 -I "$H/src/make_icon_rdef.py" "$HOME/beacon/haiku/headers/private/interface/Palette.h" \
	"$REPO/art/brand_v1/icons/netfarer_32.png" "$REPO/art/brand_v1/icons/netfarer_16.png" "$H/bundle/netfarer-icon.rdef" > /dev/null
"$HT/rc/rc" -o "$B/icons/netfarer-icon.rsrc" "$H/bundle/netfarer-icon.rdef"

# --- licences and corresponding source -------------------------------------
mkdir -p "$B/legal" "$B/source/ffmpeg" "$B/source/firefox-patches"
cp "$REPO/LICENSE" "$B/legal/LICENSE-MIT.txt"
cp "$FFSRC/nsprpub/LICENSE" "$B/legal/MPL-2.0.txt"
cp "$FFMPEGSRC/COPYING.LGPLv3" "$FFMPEGSRC/COPYING.GPLv3" "$FFMPEGSRC/COPYING.LGPLv2.1" "$B/legal/"
cp "$H/src/NOTICE.txt" "$B/legal/NOTICE.txt"
cp "$H/src/UBLOCK-ORIGIN.txt" "$B/legal/UBLOCK-ORIGIN.txt"
cp "$H/src/ffmpeg/"* "$B/source/ffmpeg/"
cp "$REPO/firefox/patches/"*.patch "$B/source/firefox-patches/"
cp "$H/src/firefox-patches/"*.patch "$B/source/firefox-patches/"
cp "$H/src/README.txt" "$B/README.txt"
sed -i "s|@VERSION@|$NF_VERSION|g; s|@TAG@|$NF_TAG|g; s|@XUL@|$XULNOTE|g" "$B/README.txt"

# --- release tarball ---------------------------------------------------------
mkdir -p "$H/dist"
tar -C "$H/bundle" --owner=0 --group=0 --numeric-owner --sort=name -cf - Netfarer \
	| xz -6 -T2 > "$H/dist/$NAME.tar.xz"

# --- sources-only tarball (licence texts, patches, build scripts) -----------
mkdir -p "$H/bundle/src-pkg/$NAME-sources"
S=$H/bundle/src-pkg/$NAME-sources
cp -r "$B/legal" "$B/source" "$B/README.txt" "$S/"
mkdir -p "$S/release-tools"
cp "$H/make_release.sh" "$S/release-tools/"
cp -r "$H/src" "$S/release-tools/src"
cp -r "$NF_RETRO/stage2" "$S/retro-stage2-draft"
tar -C "$H/bundle/src-pkg" --owner=0 --group=0 --numeric-owner --sort=name -cJf "$H/dist/$NAME-sources.tar.xz" "$NAME-sources"

# --- Haiku package -----------------------------------------------------------
P=$H/stage-hpkg
mkdir -p "$P/apps" "$P/data/deskbar/menu/Applications" "$P/bin"
cp -al "$B" "$P/apps/Netfarer"
# Own copies of the launchers (not hard links), so the icon attributes land on them only.
for f in Netfarer netfarer-retro; do
	rm "$P/apps/Netfarer/$f"; cp "$B/$f" "$P/apps/Netfarer/$f"
	"$HT/resattr/resattr" -O -o "$P/apps/Netfarer/$f" "$B/icons/netfarer-icon.rsrc"
done
# The browser binaries get the icon too: Deskbar shows a running app with the
# icon of the executable that runs (netfarer/Netfarer, which starts
# netfarer-bin), not the launcher script's.
for f in netfarer/Netfarer netfarer/netfarer-bin; do
	rm "$P/apps/Netfarer/$f"; cp "$B/$f" "$P/apps/Netfarer/$f"
	"$HT/resattr/resattr" -O -o "$P/apps/Netfarer/$f" "$B/icons/netfarer-icon.rsrc"
done
# App signatures on the launchers, so Haiku can make Netfarer the preferred app
# for web links and HTML (Beacon's first-login script does that when Netfarer is
# in the image). Netfarer's own binary keeps application/x-vnd.Mozilla-Firefox.
"$HT/addattr/addattr" -t mime BEOS:APP_SIG application/x-vnd.Beacon-Netfarer "$P/apps/Netfarer/Netfarer"
"$HT/addattr/addattr" -t mime BEOS:APP_SIG application/x-vnd.Beacon-Netfarer-Retro "$P/apps/Netfarer/netfarer-retro"
ln -s ../../../../apps/Netfarer/Netfarer "$P/data/deskbar/menu/Applications/Netfarer"
ln -s ../../../../apps/Netfarer/netfarer-retro "$P/data/deskbar/menu/Applications/Netfarer Retro"
ln -s ../apps/Netfarer/Netfarer "$P/bin/netfarer"
sed "s|@REV@|$NF_REV|g; s|@VERSION@|$NF_VERSION|g; s|@FFVERSION@|$FF_VERSION|g; s|@TAG@|$NF_TAG|g" "$H/src/PackageInfo.in" > "$H/bundle/PackageInfo"
"$HT/package/package" create -q -C "$P" -i "$H/bundle/PackageInfo" "$H/dist/netfarer-$NF_VERSION-$NF_REV-riscv64.hpkg"
"$HT/package/package" list -a "$H/dist/netfarer-$NF_VERSION-$NF_REV-riscv64.hpkg" > "$H/bundle/hpkg-listing.txt"
# Clear the host attribute emulation entries for the two launcher copies.
"$HT/rm_attrs" "$P/apps/Netfarer/Netfarer" "$P/apps/Netfarer/netfarer-retro" "$P/apps/Netfarer/netfarer/Netfarer" "$P/apps/Netfarer/netfarer/netfarer-bin"
echo "attributes in hpkg (expect 10: two icons and an app signature on each launcher, two icons on each browser binary):"
grep -c '<BEOS' "$H/bundle/hpkg-listing.txt" || true

# Earlier packages kept beside the new one (NF_KEEP_HPKG: space-separated paths).
for k in ${NF_KEEP_HPKG:-}; do cp "$k" "$H/dist/"; done

# --- checksums -----------------------------------------------------------------
cd "$H/dist"
sha256sum *.tar.xz *.hpkg > SHA256SUMS
(cd "$B" && find . -type f ! -path './source/*' ! -path './legal/*' | sort | xargs sha256sum) > "$H/dist/$NAME-files.sha256"
ls -la "$H/dist"
cat SHA256SUMS
echo "libxul: $XULNOTE"
