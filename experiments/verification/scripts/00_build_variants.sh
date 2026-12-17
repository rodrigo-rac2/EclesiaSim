#!/bin/sh
# Build the five variants of the code from the original version (commit 1d8fb91) with the English names.
# Usage: sh 00_build_variants.sh <folder of the translated original version> <destination folder>
# The source folder is not changed. Each variant is a copy of eclesiasim/ with one diff of ../corrections applied.
set -e
CLONE="$1"; DEST="$2"; HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$DEST"
for V in O P S PS PSA; do
  rm -rf "$DEST/$V"; mkdir -p "$DEST/$V/eclesiasim"
  cp "$CLONE/eclesiasim/agents.py" "$CLONE/eclesiasim/model.py" "$CLONE/eclesiasim/ga_calibration.py" "$DEST/$V/eclesiasim/"
done
(cd "$DEST/P"   && patch -p1 < "$HERE/../corrections/P_single_step.diff")
(cd "$DEST/S"   && patch -p1 < "$HERE/../corrections/S_seed_in_network.diff")
(cd "$DEST/PS"  && patch -p1 < "$HERE/../corrections/PS_step_and_seed.diff")
(cd "$DEST/PSA" && patch -p1 < "$HERE/../corrections/PSA_step_seed_random_order.diff")
