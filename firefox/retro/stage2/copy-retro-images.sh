#!/bin/sh
# Stage 2 (DRAFT, not run): copy the retro PNGs into a Firefox 160 source tree,
# next to the retro.css that netfarer-retro-stage2.patch adds.
# Usage: sh copy-retro-images.sh /path/to/firefox-160.0.1
set -e
SRC=${1:?firefox source dir}
HERE=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$SRC/browser/themes/shared/netfarer-retro/images"
cp "$HERE"/profile/chrome/images/*.png "$SRC/browser/themes/shared/netfarer-retro/images/"
echo "copied $(ls "$HERE"/profile/chrome/images/*.png | wc -l) images"
