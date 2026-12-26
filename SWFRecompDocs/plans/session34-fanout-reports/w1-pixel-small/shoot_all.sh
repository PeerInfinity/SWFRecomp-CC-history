#!/bin/bash
# shoot_all.sh <output dir>: builds the 67 probe movies in <output dir>/movies and takes every picture asked for, 4 at a time
# (Linux). From the root of SWFRecomp-CC. The movies are not in git: .gitignore keeps SWFs out of this directory.
O=$1; H=$(dirname "$0"); mkdir -p "$O"
python3 "$H/make_probes.py" . "$O/movies" || exit
{
for d in "$O"/movies/*/; do n=$(basename "$d")
  q=high; case $n in crop_low*|twips*|advfield*) q=low;; esac
  echo "python3 tools/flash-oracle/direct_shot.py $d -o $O/$n.direct.png --quality $q"
  case $n in twips*|sum_none*|sum_blur_*) echo "python3 tools/flash-oracle/run_image.py $d -o $O/$n.wrapper.png --quality $q";; esac
done; } | xargs -P 4 -I{} timeout 90 bash -c '{} 2>&1 | tail -1'
