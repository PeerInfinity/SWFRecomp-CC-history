#!/bin/bash
# apply_land.sh <scratch>: copies what land_branch.sh prepared into the main tree; stops on conflicts, dirty files or deletions
S=$1; for x in conflicts dirty deleted; do [ -s $S/$x ] && { echo "$x:"; cat $S/$x; exit 1; }; done
while read f; do mkdir -p "$(dirname "$f")"; cp --no-preserve=mode "$S/m.$(echo "$f" | tr / _)" "$f"; done < $S/files; echo "applied $(wc -l < $S/files)"
