#!/bin/bash
# irow.sh tests-dir test : one row with images
o=$SP/t/img_$(echo $2 | tr / _).log
SWFRECOMP_COMPILE_TIMEOUT=2400 flock -s /tmp/swfrecomp-cpu.lock python3 ruffle-tests/verify_output.py --tests-dir=$1 --test=$2 --mode=graphics --images --image-out-dir $SP/out --recompile --diff --verbose > $o 2>&1
echo "== $2: $(grep -iE 'PASS|FAIL|outlier|mismatch' $o | sort -u | head -8 | tr '\n' '|')"
