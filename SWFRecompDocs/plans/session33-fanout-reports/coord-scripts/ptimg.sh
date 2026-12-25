#!/bin/bash
# ptimg.sh <outdir> <P> < list : as pt.sh, graphics mode with picture comparison
O=$1; P=$2; mkdir -p $O; cd ~/CC/SWFRecomp-CC
run(){ n=$(echo $1_$2|tr / _); python3 ruffle-tests/verify_output.py --tests-dir=ruffle-tests/tests/swfs/$1 --test="$2" --mode=graphics --recompile --diff --verbose --images --image-out-dir=$O/png_$n > "$O/$n.txt" 2>&1; echo "$1 $(grep -m1 '^\[1/' "$O/$n.txt" || echo "$2 NO RESULT") | $(grep -iE 'image|outlier' "$O/$n.txt" | head -3 | tr '\n' ' ' | cut -c1-260)"; }
export -f run; export O
grep . | nice -n 10 flock /tmp/swfrecomp-cpu.lock xargs -P $P -L1 bash -c 'run "$1" "$2"' _
