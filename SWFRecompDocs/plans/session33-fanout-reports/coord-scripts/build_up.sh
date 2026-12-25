#!/bin/bash
# build_up.sh <arm> <movie...>: browser builds of the upload movies from worktree wt-<arm>
S=/tmp/claude-1000/s/606223037741/scratchpad; source ~/CC/SWFRecomp-CC/emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=4; a=$1; shift
cd $S/wt-$a || exit 1   # the tests directory "bench" is relative
for k in "$@"; do
  for try in 1 2; do OUT_ROOT=$S/web/$a flock /tmp/swfrecomp-cpu.lock bash $S/wt-$a/tools/browser-test/child_probe/build_child_probe.sh $k bench > $S/${a}_$k.log 2>&1 && break; done   # the first pass stops after the C is generated: these movies have no golden
  echo "$a $k $(tail -1 $S/${a}_$k.log | cut -c1-150)"
done
