#!/bin/bash
# cap_trace.sh <out dir> <test dir>: one trace, says whether it ends with "end"
n=$(basename $2); mkdir -p $1; timeout 100 python3 tools/flash-oracle/run_trace.py $2 -o $1/$n.txt > /dev/null 2> $1/$n.err
echo "$n rc=$? $(wc -l < $1/$n.txt) last='$(tail -n 1 $1/$n.txt | cut -c1-30)' $(tail -n 1 $1/$n.err | grep -oE 'stop=.*')"
