#!/bin/bash
# build_fl.sh: browser builds of the frame-loop movies, before (wt-prefl) and after (wt-base) the clip registry
S=/tmp/claude-1000/s/606223037741/scratchpad; source ~/CC/SWFRecomp-CC/emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=4
until [ -x $S/wt-base/SWFRecomp/build/SWFRecomp ]; do sleep 5; done; sleep 5
mkdir -p $S/wt-prefl/SWFRecomp/build; cp -r $S/wt-base/SWFRecomp/build/SWFRecomp $S/wt-prefl/SWFRecomp/build/
for a in prefl base; do for k in timeline_1600 place_1600 attach_1600; do
  OUT_ROOT=$S/web/fl_$a flock /tmp/swfrecomp-cpu.lock bash $S/wt-$a/tools/browser-test/child_probe/build_child_probe.sh $k bench > $S/fl_${a}_$k.log 2>&1; echo "$a $k rc=$? $(tail -1 $S/fl_${a}_$k.log)"
done; done
