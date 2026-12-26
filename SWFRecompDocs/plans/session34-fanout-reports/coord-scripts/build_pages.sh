#!/bin/bash
# build_pages.sh: browser builds of the three games, the bench movies and Seedling from the worktree (master + exact + button prototype)
W=/tmp/claude-1000/s/516377385523/scratchpad/wt-play; S=/tmp/claude-1000/s/516377385523/scratchpad; DO=~/CC/SWFRecomp-CC/docs2/examples/scangames
source ~/CC/SWFRecomp-CC/emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=4; cd $W/SWFRecomp || exit 1
for g in Snake Doodle_Jump N; do
  nice -n 5 flock /tmp/swfrecomp-cpu.lock ./scripts/build_test.sh flasharchive/$g wasm --graphics > $S/page_$g.log 2>&1; rc=$?
  d=$DO/s34/$g; mkdir -p $d; cp tests/flasharchive/$g/build/wasm/{$g.js,$g.wasm} $d/; cp ~/CC/SWFRecomp-CC/docs2/examples/scangames/sw/$g/{.demo_type,index.html,swf_bridge.js,test.swf,test_info.json} $d/ 2>/dev/null
  cp tests/flasharchive/$g/build/wasm/index.html $d/ 2>/dev/null; echo "$g rc=$rc $(stat -c %s $d/$g.wasm) $(date +%T)"
done
cd $W
for k in exact_translucent_300 exact_blend_50 exact_cached_50 exact_blend_grad_50 exact_static_blend_50 scan_moving_300 scan_gradient_300 scan_text_20 scan_static_20; do
  for try in 1 2; do OUT_ROOT=$S/web nice -n 5 flock /tmp/swfrecomp-cpu.lock bash tools/browser-test/child_probe/build_child_probe.sh $k bench > $S/page_$k.log 2>&1 && break; done
  echo "$k rc=$? $(ls $S/web/web/$k/*.wasm) $(date +%T)"
done
