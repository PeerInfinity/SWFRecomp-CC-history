#!/bin/bash
# build_mip2.sh: AVM2 browser builds of the two mip movies, levels on (1) and off (0), from wt-scan
S=/tmp/claude-1000/s/127315776907/scratchpad; W=/tmp/claude-1000/s/437284517972/scratchpad/wt-scan; F=SWFModernRuntime/src/rendering/render_webgpu.c
source ~/CC/SWFRecomp-CC/emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=4; cd $W || exit 1
for a in 1 0; do
  [ $a = 0 ] && { sed -i '/^static int bitmap_mip_on/,/^}/s/on = !(.*/on = 0;/' $F; git diff -U0 | grep '^[+-]'; }
  for k in mip_static_300 mip_dirty_10; do d=$S/mipb/$a/$k; mkdir -p $d; cp bench/$k/test.swf $d/; cp ~/CC/seedling_teleport_build/recompiled/config.toml $d/
    (cd $d && $W/SWFRecomp/build/SWFRecomp config.toml > recomp.log 2>&1)
    AVM2_OUT_DIR=$S/web/mipb${a}_$k nice -n 10 flock /tmp/swfrecomp-cpu.lock SWFRecomp/scripts/build_wasm_avm2.sh $k $d > $S/mipb${a}_$k.log 2>&1; echo "mipb$a $k rc=$? $(ls -la $S/web/mipb${a}_$k/*.wasm | awk '{print $5}')"
  done
done; git checkout -q -- $F
