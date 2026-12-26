#!/bin/bash
# both.sh <tag> [recompiler]: links both browser modes side by side (2 cores each, 4 in all) under the CPU lock; prints the verdicts
SP=$(cd "$(dirname "$0")"; pwd); cd ~/CC/SWFRecomp-CC/SWFRecomp; exec 9>/tmp/swfrecomp-cpu.lock; flock 9
source ~/CC/SWFRecomp-CC/emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=2
[ -n "$2" ] && { cmake --build build -j4 2>&1 | tail -1; }
(bash scripts/build_test.sh trace_swf_4 wasm > $SP/link_$1_ng.log 2>&1; echo "no graphics: $?") & a=$!
(bash scripts/build_test.sh graphics/three_boxes wasm --graphics > $SP/link_$1_g.log 2>&1; echo "graphics: $?") & b=$!
wait $a $b; grep -HiE ' error|undefined symbol' $SP/link_$1_ng.log $SP/link_$1_g.log | head
