#!/bin/bash
# build_games2.sh: browser builds of N, Snake, Doodle Jump from the main tree, with the edge switch (sw_) and without it (nosw_), to docs2/examples/scangames
S=/tmp/claude-1000/s/376031741925/scratchpad; M=~/CC/SWFRecomp-CC; O=$M/docs2/examples/scangames
source $M/emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=4; cd $M/SWFRecomp || exit 1
for g in N Snake Doodle_Jump; do for a in sw nosw; do
  v=1; [ $a = nosw ] && v=0
  SWF_EDGE_SWITCH=$v nice -n 10 flock /tmp/swfrecomp-cpu.lock ./scripts/build_test.sh flasharchive/$g wasm --graphics > $S/b_${a}_$g.log 2>&1; rc=$?
  d=$O/$a/$g; mkdir -p $d; cp tests/flasharchive/$g/build/wasm/{$g.js,$g.wasm} $d/ && cp tests/flasharchive/$g/{test.swf,test_info.json} $d/; cp $M/docs2/examples/flasharchive/$g/{.demo_type,index.html,swf_bridge.js} $d/ 2>/dev/null
  echo "$a $g rc=$rc $(stat -c %s $d/$g.wasm) $(date +%T)"
done; done
