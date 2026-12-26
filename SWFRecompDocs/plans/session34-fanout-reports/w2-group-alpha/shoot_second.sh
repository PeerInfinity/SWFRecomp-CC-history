#!/bin/bash
# shoot_second.sh <output dir>: the second set, 8 movies (child_cuts, child_rest). As shoot_all.sh, from the root of a checkout of fanout/w2-group-alpha.
O=$1; mkdir -p "$O"
python3 ruffle-tests/tests/swfs/regression/_lib/group_alpha.py "$O/movies" || exit
for d in "$O"/movies/*_child_cuts_*/ "$O"/movies/*_child_rest_*/; do n=$(basename "$d")
  q=high; case $n in *_low) q=low;; esac
  echo "python3 tools/flash-oracle/direct_shot.py $d -o $O/$n.direct.png --quality $q"
done | xargs -P 4 -I{} timeout 90 bash -c '{} 2>&1 | tail -1'
