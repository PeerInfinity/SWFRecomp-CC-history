#!/bin/bash
# apply_land.sh <land dir>: copy land_branch.sh's merged files into the tree; append-only docs that conflict keep both sides
L=$1; cd ~/CC/SWFRecomp-CC
while read f; do k=$(echo "$f" | tr / _)
  if grep -qxF "$f" $L/conflicts; then case "$f" in
    *RUFFLE_VS_FLASH_DIFFERENCES.md|*render_canary_tests.txt|*RUFFLE_COMPAT_TWEAKS.md) git merge-file -p --union $L/o.$k $L/b.$k $L/t.$k > $L/m.$k; echo "union: $f";;
    *) echo "UNRESOLVED: $f"; continue;; esac; fi
  mkdir -p "$(dirname "$f")"; cp "$L/m.$k" "$f"
done < $L/files
