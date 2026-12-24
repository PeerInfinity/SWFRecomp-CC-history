#!/bin/bash
cd ~/CC/SWFRecomp-CC; printf '%s\n' "$@" | xargs -P5 -I{} bash -c 'x={}; $SP/irow.sh ruffle-tests/tests/swfs/${x%%:*} ${x#*:}'
