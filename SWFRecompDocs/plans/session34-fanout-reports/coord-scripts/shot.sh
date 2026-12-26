#!/bin/bash
# shot.sh <test dir> <out.png> <quality> [args]
q=$3; d=$1; o=$2; shift 3
timeout 90 python3 tools/flash-oracle/direct_shot.py $d -o $o --quality $q "$@" 2>&1 | tail -1
