#!/bin/sh
# SPDX-License-Identifier: MIT
# Webscape Netfarer 0.5-1: repack of the Netfarer 0.2-10 package contents with
# a new version, README.txt and PackageInfo. No binary changes.
#
#   sh repack_0.5.sh        (run once; refuses to overwrite dist/)
#
# Inputs, in this folder:
#   stage/      the 0.2-10 package tree (bin/, data/, apps/Netfarer/) without
#               the four attributed files (see below), README.txt for 0.5
#   pristine/   Netfarer, netfarer-retro, netfarer/Netfarer, netfarer/netfarer-bin
#               taken from the 0.2-10 hpkg (contents identical to the 0.2-5 bundle)
#   PackageInfo the 0.5-1 package description
# stage/apps/Netfarer/source/ holds the repository's firefox/patches/ and ffmpeg/
# (the corrected patch set), legal/NOTICE.txt is tools/release/src/NOTICE.txt.
#
# ATTRIBUTE LESSON: Haiku icons (BEOS:L:STD_ICON, BEOS:M:STD_ICON) and app
# signatures (BEOS:APP_SIG) are file attributes. On Linux they only exist in the
# Haiku build tools' attribute emulation, so `package extract` + repack on Linux
# drops them (0.2-9 lost every Deskbar icon this way). They must be put back
# with resattr/addattr before `package create`, and the result checked:
# `package list -a` must show 10 '<BEOS' lines. rm_attrs removes the emulated
# attributes AND the files themselves, so it runs on throw-away copies only.
set -e
H=$(cd "$(dirname "$0")" && pwd)
HT=${HT:-$HOME/beacon/haiku-k1-07/generated.riscv64/objects/linux/x86_64/release/tools}
REPO=${REPO:-$HOME/beacon/netfarer-pub_v1}
VER=0.5
REV=1
NAME=netfarer-$VER-riscv64
for f in "$HT/package/package" "$HT/resattr/resattr" "$HT/addattr/addattr" "$HT/rm_attrs"; do
	[ -x "$f" ] || { echo "missing tool: $f"; exit 1; }
done
[ -e "$H/dist" ] && { echo "dist/ exists: use a new folder (nf-0.5_v2)"; exit 1; }
mkdir -p "$H/dist" "$H/work"
A=$H/stage/apps/Netfarer
F="Netfarer netfarer-retro netfarer/Netfarer netfarer/netfarer-bin"

# 1. the four launcher/browser files: own copies (new inodes) from pristine/
for f in $F; do
	[ -e "$A/$f" ] && { echo "unexpected: $A/$f exists"; exit 1; }
	cp -p "$H/pristine/$f" "$A/$f"
done

# 2. release tarball (the Netfarer folder; tar carries no Haiku attributes)
tar -C "$H/stage/apps" --owner=0 --group=0 --numeric-owner --sort=name -cf - Netfarer \
	| xz -6 -T2 > "$H/dist/$NAME.tar.xz"

# 3. attributes, exactly as make_release.sh: icons on the two launchers and the
#    two browser binaries, app signatures on the two launchers
for f in $F; do
	"$HT/resattr/resattr" -O -o "$A/$f" "$A/icons/netfarer-icon.rsrc"
done
"$HT/addattr/addattr" -t mime BEOS:APP_SIG application/x-vnd.Beacon-Netfarer "$A/Netfarer"
"$HT/addattr/addattr" -t mime BEOS:APP_SIG application/x-vnd.Beacon-Netfarer-Retro "$A/netfarer-retro"

# 4. package
"$HT/package/package" create -q -C "$H/stage" -i "$H/PackageInfo" "$H/dist/netfarer-$VER-$REV-riscv64.hpkg"
"$HT/package/package" list -a "$H/dist/netfarer-$VER-$REV-riscv64.hpkg" > "$H/listing.txt"

# 5. clear the emulated attributes (this deletes the four files), then put
#    plain copies back so stage/ stays a complete tree
"$HT/rm_attrs" $(for f in $F; do echo "$A/$f"; done)
for f in $F; do cp -p "$H/pristine/$f" "$A/$f"; done

N=$(grep -c '<BEOS' "$H/listing.txt" || true)
echo "attributes in hpkg: $N (expect 10)"
[ "$N" -eq 10 ] || { echo "WRONG attribute count: refusing"; rm -f "$H/dist/netfarer-$VER-$REV-riscv64.hpkg"; exit 1; }

# 6. sources tarball: licences, our patches and build scripts, README,
#    release tools, Firefox build notes.
S=$H/work/src-pkg/$NAME-sources
mkdir -p "$S"
cp -r "$A/legal" "$A/source" "$A/README.txt" "$S/"
mkdir -p "$S/firefox-build" "$S/release-tools"
cp "$REPO/firefox/PATCHES.md" "$REPO/firefox/PROVENANCE.md" "$REPO/firefox/BUILD.md" \
	"$REPO/firefox/mozconfig_netfarer_riscv64" "$REPO/firefox/mozconfig_riscv64" \
	"$REPO/firefox/fix-checksums.py" "$REPO/firefox/mmapfix.c" "$S/firefox-build/"
cp "$REPO/tools/release/make_release.sh" "$REPO/tools/release/ATTRIBUTES.md" "$H/repack_0.5.sh" "$S/release-tools/"
cp -r "$REPO/tools/release/src" "$S/release-tools/src"
cp "$H/PackageInfo" "$S/release-tools/PackageInfo-0.5-1"
cp -r "$REPO/firefox/retro/stage2" "$S/retro-stage2-draft"
tar -C "$H/work/src-pkg" --owner=0 --group=0 --numeric-owner --sort=name -cJf "$H/dist/$NAME-sources.tar.xz" "$NAME-sources"

# 7. checksums
cd "$H/dist"
sha256sum *.tar.xz *.hpkg > SHA256SUMS
(cd "$A" && find . -type f ! -path './source/*' ! -path './legal/*' | sort | xargs sha256sum) > "$H/dist/$NAME-files.sha256"
ls -la "$H/dist"
cat SHA256SUMS
