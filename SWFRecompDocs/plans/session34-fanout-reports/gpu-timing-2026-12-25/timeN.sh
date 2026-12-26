#!/bin/bash
# timeN.sh: N on the real GPU, interleaved: s34 (before the fast look-up, old buttons), s34c (landings 13 to 16), s34d (and the scene merge); mouse moving, then at rest
W='C:\playwright\s34_2026-12-25'; mkdir -p /mnt/c/playwright/s34_2026-12-25/g_final{1,2}; cd /mnt/c/playwright; e=edges=accurate:scene=0:blend=0:button_events=; x=edges=accurate:scene=1:blend=1:button_events=1
uptime; timeout 330 python.exe "$W\\game_ab_win.py" "$W\\g_final1" 2 s34:${e}0,s34c:${e}1,s34d:${e}1 N+mouse 2>&1 | tr -d '\r'
uptime; timeout 330 python.exe "$W\\game_ab_win.py" "$W\\g_final2" 2 s34:${e}0,s34d:${e}1,s34d:$x N 2>&1 | tr -d '\r'; uptime; date
