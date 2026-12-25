#!/bin/bash
# build_scan.sh <0|2>: browser builds of the four scan movies with HIGH_SCAN set
S=/tmp/claude-1000/s/437284517972/scratchpad; source ~/CC/SWFRecomp-CC/emsdk/emsdk_env.sh >/dev/null 2>&1; export EMCC_CORES=4 EMCC_CFLAGS="-DHIGH_SCAN=$1"
cd $S/wt-scan || exit 1
for k in scan_moving_300 scan_static_20 scan_text_20 scan_gradient_300; do
  for try in 1 2; do OUT_ROOT=$S/web/scan$1 flock /tmp/swfrecomp-cpu.lock bash tools/browser-test/child_probe/build_child_probe.sh $k bench > $S/scan$1_$k.log 2>&1 && break; done
  echo "scan$1 $k $(tail -1 $S/scan$1_$k.log | cut -c1-150)"
done
