#!/bin/bash
# rows.sh <tests dir> <file of names> <out dir> [mode options]: runs the rows with pictures, 4 at a time, under the box's CPU lock; prints one line each
T=$1; L=$2; O=$3; M=${4:-"--mode=graphics --images"}; mkdir -p $O; cd ~/CC/SWFRecomp-CC; export T O M
exec 9>/tmp/swfrecomp-cpu.lock; flock 9
head -1 $L | xargs -I{} sh -c 'python3 ruffle-tests/verify_output.py --tests-dir=$T --test={} $M --json $O/{}.json > $O/{}.log 2>&1'
tail -n +2 $L | xargs -P4 -I{} sh -c 'python3 ruffle-tests/verify_output.py --tests-dir=$T --test={} $M --json $O/{}.json > $O/{}.log 2>&1'
while read n; do echo "$n: $(grep -iE 'pass|fail|image|outlier|differ' $O/$n.log | tr '\n' ' ' | tr -s ' =' | cut -c1-230)"; done < $L
