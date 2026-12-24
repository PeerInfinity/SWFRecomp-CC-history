#!/bin/bash
# usage: runrow.sh suite/test   (one row, graphics, shared CPU lock)
s=${1%%/*}; t=${1#*/}; o=$SP/t/$(echo $1|tr / _).log
SWFRECOMP_COMPILE_TIMEOUT=2400 flock -s /tmp/swfrecomp-cpu.lock python3 ruffle-tests/verify_output.py --tests-dir=ruffle-tests/tests/swfs/$s --test=$t --mode=graphics --recompile --diff --verbose > $o 2>&1
echo "$1: $(grep -oE 'COMPILE_FAIL|output_mismatch|ruffle_matched|runtime_error|\bPASS\b|\bpass(ed)?: *[0-9]+' $o | sort | uniq -c | tr '\n' ' ') | $(tail -1 $o | cut -c1-120)"
