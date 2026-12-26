#!/bin/bash
# font_round.sh <n>: builds round n of w1-font-ramp's movies, checks the sums, photographs them, pushes the pictures
SP=/tmp/claude-1000/s/516377385523/scratchpad; R=SWFRecompDocs/plans/session34-fanout-reports; D=~/CC/SWFRecomp-CC-history/$R; Q=$SP/w/font/$R/w1-font-ramp; cd ~/CC/SWFRecomp-CC
git archive origin/fanout/w1-font-ramp $R/w1-font-ramp | tar x -C $SP/w/font; python3 $Q/make_probes$1.py . $Q > /dev/null; (cd $Q && sha256sum -c --quiet SHA256SUMS$1) || exit 1
L=$(awk '{print $2}' $Q/SHA256SUMS$1 | xargs -n1 dirname | sort -u | sed 's#^\./##')
echo "$L" | xargs -P4 -I{} $D/coord-scripts/shot.sh $Q/{} $Q/{}/flash.png high | grep -c settled; echo "$L" | wc -l
for n in $L; do cp $Q/$n/flash.png $D/wave-1-captures/w1-font-ramp/$n.png; done; $D/coord-scripts/push_caps.sh "Add round $1 of Flash pictures of font names" wave-1-captures coord-scripts
