#!/bin/bash
SP=/tmp/claude-1000/s/516377385523/scratchpad; t=$1; P=$2; G=ruffle-tests/tests/swfs/regression; d=$G/$t
if grep -q 'quality = "low"' $d/test.toml; then python3 $P/root_goldens/set_low.py $d $SP/low/$t || exit; d=$SP/low/$t; fi
w=$(python3 -c "from PIL import Image;print('%dx%d'%Image.open('$G/$t/output.expected.png').size)")
timeout 60 python3 $SP/nopin.py $d -o $P/root_goldens/$t.root.png --window $w --max-duration 9 > $SP/np.$t.log 2>&1 || { echo "$t FAILED"; tail -2 $SP/np.$t.log; }
