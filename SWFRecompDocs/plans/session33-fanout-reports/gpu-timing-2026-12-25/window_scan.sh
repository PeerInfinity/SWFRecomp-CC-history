#!/bin/bash
# window_scan.sh: HIGH scan off (scan0) / on (scan2), mips off (mip0) / on (mip1); interleaved rounds on the real GPU. Needs docs2 on port 8010.
W='C:\playwright\pb_2026-12-25'; cd /mnt/c/playwright
pg(){ o=$1; shift; echo "=== $o load $(cut -d' ' -f1 /proc/loadavg)"; python.exe "$W\\page_ab_win.py" "$W\\$o.json" 5 4 7 "$@" 2>&1 | tr -d '\r'; }
q='index.html?perfhud=1&perfbench=1'; e=examples/scan
for k in moving_300 static_20 text_20 gradient_300; do pg scan_$k $e/scan0_$k/$q $e/scan2_$k/$q; done
for k in mip_static_300 mip_dirty_10; do pg $k $e/mip0_$k/$q $e/mip1_$k/$q; done
