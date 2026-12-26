#!/bin/bash
# small_round.sh '<name regex>' "<subject>": builds w1-pixel-small's movies from its branch, photographs those that match as its shoot_all.sh would, pushes the pictures
SP=/tmp/claude-1000/s/516377385523/scratchpad; R=SWFRecompDocs/plans/session34-fanout-reports; D=~/CC/SWFRecomp-CC-history/$R; W=$(mktemp -d $SP/w/small.XXXX); cd ~/CC/SWFRecomp-CC
git archive origin/fanout/w1-pixel-small $R/w1-pixel-small ruffle-tests/tests/swfs/regression | tar x -C $W; python3 $W/$R/w1-pixel-small/make_probes.py $W $W/m || exit 1; mkdir $W/out
for n in $(ls $W/m | grep -E "$1"); do q=high; case $n in crop_low*|twips*|advfield*) q=low;; esac; echo "python3 tools/flash-oracle/direct_shot.py $W/m/$n -o $W/out/$n.direct.png --quality $q"; done | xargs -P4 -I{} timeout 90 bash -c '{} 2>&1 | tail -1 | sed "s/.*at (/at (/"'
echo "asked $(ls $W/m | grep -cE "$1"), got $(ls $W/out | wc -l), distinct $(md5sum $W/out/* | cut -c1-32 | sort -u | wc -l)"
cp $W/out/*.png $D/wave-1-captures/w1-pixel-small/; $D/coord-scripts/push_caps.sh "$2" wave-1-captures coord-scripts
