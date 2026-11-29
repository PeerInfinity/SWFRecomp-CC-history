#!/bin/bash
# round.sh <round_no> - one INTERLEAVED round (2026-11-28): every arm once, fixed
# order, ours then Ruffle per title. Fresh HEAD wasm in avm2/n28_<t>/, current
# Ruffle master profiling bundle in avm2/n28_<t>_ruffle/, byte-identical SWFs.
# Changes vs pb_2026-07-20/round.sh:
#  - RWF/RWIC click "New Game" directly on both engines (the 07-20 sweep landed on
#    Awards and only reached a level by accident ~45 s later).
#  - Ruffle RWF/RWIC are served as www.maxgames.com (PB_SITE_HOST): these titles
#    site-lock on LocalConnection.domain and blank on "localhost". Ours gets the
#    same via SWF_URL at build time. The 07-20 "Ruffle renders nothing" was this.
#  - before every arm: log load + top CPU processes (quiet-machine record).
R=$1
D=/mnt/c/playwright/pb_2026-11-28
W='C:\playwright\pb_2026-11-28'
OURS="python.exe $(wslpath -w $D/pb_ours_win.py)"
RUF="python.exe $(wslpath -w $D/pb_ruffle_win.py)"
SWEEP="0.25,0.631;0.5,0.5;0.5,0.62;0.5,0.72;0.35,0.6;0.65,0.6"
clean() { tr -d '\r' | grep -viE 'wsl.localhost|CMD.EXE|UNC paths'; }
quiet() {  # wait (max 10 min) for 1-min load < 4, then record the state
  for i in $(seq 60); do
    l=$(cut -d' ' -f1 /proc/loadavg); awk "BEGIN{exit !($l<4.0)}" && break; sleep 10; done
  echo "LOAD $(date +%T) $(cut -d' ' -f1-3 /proc/loadavg) top: $(ps -eo pcpu,comm --sort=-pcpu | sed -n 2,4p | tr -s ' ' | tr '\n' ';') win_cpu%: $(powershell.exe -NoProfile -Command "[math]::Round((Get-Counter '\\Processor(_Total)\\% Processor Time' -SampleInterval 1 -MaxSamples 2).CounterSamples.CookedValue[-1],1)" 2>/dev/null | tr -d '\r')"
}
arm() { echo "--- $1 $2"; quiet; }
echo "##### ROUND $R  $(date +%T)"
arm ours seedling;   $OURS n28_seedling "$W\\ours_seedling_r$R.json" 20 5 30 "0.5,0.5" 0 2>&1 | clean
arm ruffle seedling; $RUF  n28_seedling_ruffle "$W\\ruffle_seedling_r$R.json" 5 30 "0.5,0.5" 0 2>&1 | clean
arm ours rwk;        $OURS n28_rwk "$W\\ours_rwk_r$R.json" 20 5 30 "0.25,0.631" 2>&1 | clean
arm ruffle rwk;      $RUF  n28_rwk_ruffle "$W\\ruffle_rwk_r$R.json" 5 30 "0.25,0.631" 2>&1 | clean
arm ours rwp;        $OURS n28_rwp "$W\\ours_rwp_r$R.json" 20 5 30 "$SWEEP" 2>&1 | clean
arm ruffle rwp;      $RUF  n28_rwp_ruffle "$W\\ruffle_rwp_r$R.json" 5 30 "0.5,0.5;0.25,0.631;0.5,0.62;0.5,0.72" 2>&1 | clean
arm ours rwf;        $OURS n28_rwf "$W\\ours_rwf_r$R.json" 20 5 30 "0.656,0.365" 2>&1 | clean
arm ruffle rwf;      PB_SITE_HOST=www.maxgames.com WSLENV=PB_SITE_HOST $RUF n28_rwf_ruffle "$W\\ruffle_rwf_r$R.json" 5 30 "0.656,0.365" 2>&1 | clean
arm ours rwic;       $OURS n28_rwic "$W\\ours_rwic_r$R.json" 20 5 30 "0.5,0.365" 2>&1 | clean
arm ruffle rwic;     PB_SITE_HOST=www.maxgames.com WSLENV=PB_SITE_HOST $RUF n28_rwic_ruffle "$W\\ruffle_rwic_r$R.json" 5 30 "0.5,0.365" 2>&1 | clean
echo "##### ROUND $R DONE $(date +%T)"
