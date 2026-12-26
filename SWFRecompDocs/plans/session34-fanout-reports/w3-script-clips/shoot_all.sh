#!/bin/bash
# shoot_all.sh <output dir>: builds the 10 movies of regression/_lib/script_clips.py in <output dir>/movies and takes one picture of each,
# 4 at a time (Linux). From the root of a checkout of fanout/w3-script-clips.
O=$1; mkdir -p "$O"
python3 ruffle-tests/tests/swfs/regression/_lib/script_clips.py "$O/movies" || exit
for d in "$O"/movies/*/; do n=$(basename "$d")
  q=high; case $n in *_low) q=low;; esac
  echo "python3 tools/flash-oracle/direct_shot.py $d -o $O/$n.direct.png --quality $q"
done | xargs -P 4 -I{} timeout 90 bash -c '{} 2>&1 | tail -1'
