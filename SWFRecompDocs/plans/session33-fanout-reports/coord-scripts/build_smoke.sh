#!/bin/bash
# after the games: browser pages of the smoke fixtures
S=/tmp/claude-1000/s/376031741925/scratchpad; cd ~/CC/SWFRecomp-CC; source emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=4 OUT_ROOT=$S/smoke
while [ "$(grep -c 'rc=' $1)" -lt 6 ]; do sleep 5; done
b(){ flock /tmp/swfrecomp-cpu.lock bash tools/browser-test/child_probe/build_child_probe.sh $1 $2 > $S/smoke_$1.log 2>&1; echo "$1 rc=$? $(date +%T)"; }
for k in place_1600 churn_1600; do b $k $S/bench; done
for k in avm1_scrollrect_made_clips avm1_loaded_movie_spawn avm1_loaded_movie_spawn_deep avm1_mask_edges_high; do b $k ruffle-tests/tests/swfs/regression; done
