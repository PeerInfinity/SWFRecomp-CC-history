#!/bin/bash
# mouse.sh <dir> <n>: one trace with the mouse replayed
timeout 200 python3 tools/flash-oracle/run_trace.py $1 --mouse --type-after ready --max-duration $(( $(grep -oE "[0-9]+" $1/test.toml | head -1) * 3 / 10 + 20 )) -o $1/flash.$2.txt > /dev/null 2> $1/err.$2; echo "$(basename $1) $2 rc=$? $(wc -l < $1/flash.$2.txt) $(tail -1 $1/err.$2 | cut -c1-140)"
