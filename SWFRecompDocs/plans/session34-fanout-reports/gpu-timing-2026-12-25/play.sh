#!/bin/bash
# play.sh: session 34's second window: the input probe in headless Chrome, four games by hand-like clicks, N with the faster look-up. Box lock held.
SP=<scratch>; W='C:\playwright\s34_2026-12-25'; l(){ echo "=== $* load $(cut -d' ' -f1 /proc/loadavg) $(date +%T)"; }
l probe; cd ~/CC/SWFRecomp-CC; timeout 420 node tools/browser-test/input_probe/run.js SWFRecomp/build/input_probe/web 2>&1 | tail -70
cd /mnt/c/playwright; p(){ timeout 240 python.exe "$W\\play_win.py" "$W\\play" "$W\\$1.json" "$2" 0,1,2 $1 2>&1 | tr -d '\r'; }
l play; for g in n:N snake:Snake dj:Doodle_Jump; do p ${g%%:*} "demo.html?test=wasm_probes/scangames/s34/${g##*:}&perfhud=1"; done; p seedling "demo.html?test=avm2/s34_seedling&perfhud=1"
l profile; for m in 0 1; do timeout 120 python.exe "$W\\prof_win.py" "$W\\prof_$m.json" $m 2>&1 | tr -d '\r'; done
l mouse; a=edges=accurate:scene=0:blend=0:button_events=; timeout 700 python.exe "$W\\game_ab_win.py" "$W\\g_fast" 2 s34:${a}0,s34:${a}1,s34fast:${a}0,s34fast:${a}1,s34fast:${a}2 N+mouse 2>&1 | tr -d '\r'
l end
