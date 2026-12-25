#!/bin/bash
# build_ab.sh: recompile and wasm-build Seedling and Robot Wants Kitty with master (wt-base) and with master + w1-avm2-ops (wt-ops)
S=/tmp/claude-1000/s/606223037741/scratchpad; source ~/CC/SWFRecomp-CC/emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=4
L="flock /tmp/swfrecomp-cpu.lock"
for a in base ops; do
  mkdir -p $S/wt-$a/SWFRecomp/build; (cd $S/wt-$a/SWFRecomp/build && cmake .. >/dev/null && $L cmake --build . -j4 2>&1 | tail -1)
done
for g in rwk seedling; do for a in base ops; do
  src=~/CC/rwk_build/recompiled; [ $g = seedling ] && src=~/CC/seedling_teleport_build/recompiled
  d=$S/ab/$a/$g; mkdir -p $d; cp $src/test.swf $src/config.toml $d/
  (cd $d && $L $S/wt-$a/SWFRecomp/build/SWFRecomp config.toml > recomp.log 2>&1; echo "$a $g recomp rc=$? $(du -sh RecompiledABC | cut -f1)")
  t0=$(date +%s); AVM2_OUT_DIR=$S/web/ab_${g}_$a $L $S/wt-$a/SWFRecomp/scripts/build_wasm_avm2.sh ab_${g}_$a $d > $S/ab_${g}_$a.log 2>&1
  echo "$a $g wasm rc=$? $(( $(date +%s)-t0 ))s $(stat -c%s $S/web/ab_${g}_$a/ab_${g}_$a.wasm)"
done; done
