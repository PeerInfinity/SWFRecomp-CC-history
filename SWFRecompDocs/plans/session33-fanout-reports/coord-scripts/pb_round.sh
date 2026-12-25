#!/bin/bash
# round.sh <round>: one interleaved round of the session 33 A/B (master against master + w1-avm2-ops), order reversed on even rounds
R=$1; W='C:\playwright\pb_2026-12-25'
A="base ops"; [ $((R % 2)) = 0 ] && A="ops base"
for g in seedling rwk; do for a in $A; do
  s="0.25,0.631"; w=1; [ $g = seedling ] && { s="0.5,0.5"; w=0; }
  echo "--- r$R $g $a load $(cut -d' ' -f1 /proc/loadavg)"
  python.exe "$W\\pb_ours_win.py" ab_${g}_$a "$W\\${g}_${a}_r$R.json" 12 4 20 "$s" $w 2>&1 | tr -d '\r' | grep -E 'ADAPTER|GAMEPLAY|STATE|WARN|rror'
done; done
