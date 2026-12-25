#!/bin/bash
# build_games.sh: browser builds of N, Snake, Doodle Jump with HIGH_SCAN 0 and 2 from wt-scan, copied to docs2/examples/scangames/s<arm>_<game>
S=/tmp/claude-1000/s/127315776907/scratchpad; W=/tmp/claude-1000/s/437284517972/scratchpad/wt-scan; O=~/CC/SWFRecomp-CC/docs2/examples/scangames
source ~/CC/SWFRecomp-CC/emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=4; cd $W/SWFRecomp || exit 1
for g in Snake Doodle_Jump N; do for a in 0 2; do
  EMCC_CFLAGS="-DHIGH_SCAN=$a" nice -n 10 flock /tmp/swfrecomp-cpu.lock ./scripts/build_test.sh flasharchive/$g wasm --graphics > $S/game${a}_$g.log 2>&1; rc=$?
  d=$O/s${a}_$g; mkdir -p $d; cp tests/flasharchive/$g/build/wasm/{$g.js,$g.wasm} $d/ && cp tests/flasharchive/$g/{test.swf,test_info.json} $d/; cp ~/CC/SWFRecomp-CC/docs2/examples/flasharchive/$g/{.demo_type,index.html,swf_bridge.js} $d/ 2>/dev/null
  echo "s$a $g rc=$rc $(stat -c %s $d/$g.wasm) $(date +%T)"
done; done
