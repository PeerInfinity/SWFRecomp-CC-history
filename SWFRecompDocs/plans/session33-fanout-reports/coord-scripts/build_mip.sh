#!/bin/bash
# build_mip.sh: browser builds of the two mip movies, mips on (mip1) and off (mip0)
S=/tmp/claude-1000/s/794361174158/scratchpad; cd /tmp/claude-1000/s/437284517972/scratchpad/wt-scan || exit 1
source ~/CC/SWFRecomp-CC/emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=4; F=SWFModernRuntime/src/rendering/render_webgpu.c
for a in 0; do
  [ $a = 0 ] && sed -i "/^static int bitmap_mip_on/,/^}/s/^\t\ton = !(.*/\t\ton = 0;/" $F && git diff -U0 | cat
  for k in mip_static_300 mip_dirty_10; do
    for try in 1 2; do OUT_ROOT=$S/web/mip$a flock /tmp/swfrecomp-cpu.lock bash tools/browser-test/child_probe/build_child_probe.sh $k bench > $S/mip${a}_$k.log 2>&1 && break; done
    echo "mip$a $k $(tail -1 $S/mip${a}_$k.log | cut -c1-150)"
  done
done; git checkout -q -- $F
