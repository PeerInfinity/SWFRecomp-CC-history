#!/bin/bash
# window_sw.sh: the three games on the real GPU: fast and accurate of the build with the switch, against the build without it. docs2 on port 8010, box lock held (withbox.mjs).
W='C:\playwright\pb_2026-12-25'; cd /mnt/c/playwright; echo "load $(cut -d' ' -f1 /proc/loadavg) $(date +%T)"
python.exe "$W\\game_ab_win.py" "$W\\sw" ${1:-3} nosw,sw-fast,sw-accurate N,Snake,Doodle_Jump 2>&1 | tr -d '\r'; echo "load $(cut -d' ' -f1 /proc/loadavg) $(date +%T)"
