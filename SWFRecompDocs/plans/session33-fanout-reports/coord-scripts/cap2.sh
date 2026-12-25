O=$1; shift; n=$1; shift
timeout 100 python3 tools/flash-oracle/run_trace.py $O/$n "$@" > $O/$n.lnx.txt 2> $O/$n.err; echo "$n rc=$? lines=$(wc -l < $O/$n.lnx.txt) $(tail -1 $O/$n.err | cut -c1-120)"
