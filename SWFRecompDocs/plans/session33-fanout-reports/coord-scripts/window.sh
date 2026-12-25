#!/bin/bash
# window.sh: the real-GPU timings of one quiet window, most important first. Needs docs2 on port 8010.
S=/tmp/claude-1000/s/437284517972/scratchpad; W='C:\playwright\pb_2026-12-25'; cd /mnt/c/playwright
for r in 1 2 3; do bash $S/pb_round.sh $r; done
pg(){ o=$1; shift; echo "=== $o load $(cut -d' ' -f1 /proc/loadavg)"; python.exe "$W\\page_ab_win.py" "$W\\$o.json" 3 5 7 "$@" 2>&1 | tr -d '\r'; }
q='index.html?perfhud=1&perfbench=1'
for k in timeline place attach; do pg fl_$k examples/fl/prefl_$k/$q examples/fl/base_$k/$q; done
for k in ${UP:-shapes_1000x1 text_200x1 blur_20x20 redraw_1000x100 bitmaps_300x300}; do pg up_$k examples/up/upold_$k/$q examples/up/upnew_$k/$q; done
