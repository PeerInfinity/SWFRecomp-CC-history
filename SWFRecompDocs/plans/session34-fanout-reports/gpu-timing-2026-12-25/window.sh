#!/bin/bash
# window.sh: session 34's quiet window on the real GPU. docs2 on port 8010, box lock held (withbox.mjs).
W='C:\playwright\s34_2026-12-25'; cd /mnt/c/playwright; l(){ echo "=== $* load $(cut -d' ' -f1 /proc/loadavg) $(date +%T)"; }
o='s34:edges=accurate:scene=0:blend=0:button_events=0'; n='s34:edges=accurate:scene=1:blend=1:button_events=0'; f='s34:edges=fast:button_events=0'
g(){ python.exe "$W\\game_ab_win.py" "$W\\$1" "$2" "$3" "$4" 2>&1 | tr -d '\r'; }
mkdir -p s34_2026-12-25/{g_main,g_old,g_mouse}
l games; g g_main 3 $o,$n,$f N,Snake,Doodle_Jump
l bench; for k in exact_blend_50 exact_translucent_300 exact_cached_50 exact_static_blend_50 scan_moving_300 scan_gradient_300 scan_text_20 scan_static_20; do
  q="examples/scan/s34_$k/index.html?perfhud=1&perfbench=1"; x=; y="$q&edges=fast"; l $k
  case $k in scan_*) y=;; esac
  case $k in scan_static_20|exact_static_blend_50|scan_moving_300|scan_text_20) m="${q/s34_/s34n_}"; x="$m&edges=accurate&scene=0&blend=0 $m&edges=accurate&scene=1&blend=1";; esac
  python.exe "$W\\page_ab_win.py" "$W\\$k.json" 3 3 6 "$q&edges=accurate&scene=0&blend=0" "$q&edges=accurate&scene=1&blend=1" $y $x 2>&1 | tr -d '\r'; done
l old; g g_old 2 s34old:edges=accurate,$o,s34new:edges=accurate:scene=1:blend=1:button_events=0 N
l mouse; b='s34:edges=accurate:scene=0:blend=0:button_events='; g g_mouse 2 ${b}0,${b}1,${b}2 N+mouse
l end
