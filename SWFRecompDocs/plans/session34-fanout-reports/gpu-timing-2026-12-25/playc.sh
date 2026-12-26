#!/bin/bash
# playc.sh: plays five games on the pages before landing 13 (s34) and on the new ones (s34c), button mode 1; the new ones as their builds finish. Box lock held.
W='C:\playwright\s34_2026-12-25'; L=$1   # the output of the page builds
cd /mnt/c/playwright
p(){ timeout 100 python.exe "$W\\play_win.py" "$W\\playc" "$W\\$1.json" "$2" $4 $3 2>&1 | tr -d '\r'; }
q(){ echo "demo.html?test=wasm_probes/scangames/$1&perfhud=1"; }
( p n "$(q s34/N)" n_old 1 & p snake2 "$(q s34/Snake)" snake_old 1 & wait; p dj2 "$(q s34/Doodle_Jump)" dj_old 1 & p seedling "demo.html?test=avm2/s34_seedling&perfhud=1" seed_old 1 & wait )
w(){ for i in $(seq 60); do grep -q "^$1 rc=" $L && return; sleep 5; done; echo "$1 not built"; }
w N; p n "$(q s34c/N)" n_new 1; w Snake; p snake2 "$(q s34c/Snake)" snake_new 1; w Doodle_Jump; p dj2 "$(q s34c/Doodle_Jump)" dj_new 1
w Tetris; p tetris "$(q s34c/Tetris)" tetris_new 1; w seedling; p seedling "demo.html?test=avm2/s34c_seedling&perfhud=1" seed_new 1; date
