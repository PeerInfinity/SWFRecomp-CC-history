#!/bin/bash
# pt.sh <outdir> <mode> <P> < list of "suite test" lines : one test per job, run in parallel under the box CPU lock
O=$1; M=$2; P=$3; mkdir -p $O; cd ~/CC/SWFRecomp-CC
run(){ python3 ruffle-tests/verify_output.py --tests-dir=ruffle-tests/tests/swfs/$1 --test="$2" --mode=$M --recompile --diff --verbose > "$O/$(echo $1_$2|tr / _).txt" 2>&1; echo "$1 $(grep -m1 '^\[1/' "$O/$(echo $1_$2|tr / _).txt" || echo "$2 NO RESULT")"; }
export -f run; export O M
grep . | nice -n 10 flock /tmp/swfrecomp-cpu.lock xargs -P $P -L1 bash -c 'run "$1" "$2"' _
