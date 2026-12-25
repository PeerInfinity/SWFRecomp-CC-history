#!/bin/bash
# window_scan2.sh: HIGH scan off (scanb0) / on (scanb2) at 40b8be441, interleaved rounds on the real GPU. Needs docs2 on port 8010.
W='C:\playwright\pb_2026-12-25'; cd /mnt/c/playwright
pg(){ o=$1; shift; echo "=== $o load $(cut -d' ' -f1 /proc/loadavg)"; python.exe "$W\\page_ab_win.py" "$W\\$o.json" 5 4 7 "$@" 2>&1 | tr -d '\r'; }
q='index.html?perfhud=1&perfbench=1'; e=examples/scan
for k in gradient_300 moving_300 text_20 static_20; do pg scanb_$k $e/scanb0_$k/$q $e/scanb2_$k/$q; done
