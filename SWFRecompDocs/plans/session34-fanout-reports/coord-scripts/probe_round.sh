#!/bin/bash
# probe_round.sh <slug> <wave dir> '<name regex>' "<commit subject>": builds a slot's movies from its branch with its make_probes.py, checks SHA256SUMS,
# photographs those that match with direct_shot.py (4 at a time; LOW when the name says low), pushes the pictures
R=SWFRecompDocs/plans/session34-fanout-reports; D=~/CC/SWFRecomp-CC-history/$R; W=$(mktemp -d ${SP:?scratchpad}/probe.XXXX); cd ~/CC/SWFRecomp-CC
git archive origin/fanout/$1 $R/$1 ruffle-tests/tests/swfs/regression | tar x -C $W; Q=$W/$R/$1; (cd $W && python3 $Q/make_probes.py $W $W/m) | tail -3
(cd $W/m && sha256sum -c --quiet $Q/SHA256SUMS 2>&1 | tail -3); mkdir -p $W/out $D/$2/$1
N=$(ls $W/m | grep -E "$3")
for n in $N; do q=high; case $n in *low*) q=low;; esac; echo "python3 tools/flash-oracle/direct_shot.py $W/m/$n -o $W/out/$n.png --quality $q"; done | xargs -P4 -I{} timeout 100 bash -c '{} 2>&1 | tail -1'
echo "asked $(echo "$N" | wc -l), got $(ls $W/out | wc -l), distinct $(md5sum $W/out/*.png | cut -c1-32 | sort -u | wc -l) in $W/out"
cp $W/out/*.png $D/$2/$1/ && $D/coord-scripts/push_caps.sh "$4" $2 coord-scripts
