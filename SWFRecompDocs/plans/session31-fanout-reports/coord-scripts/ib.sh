#!/bin/bash
cd ~/CC/SWFRecomp-CC; printf '%s\n' "$@" | xargs -P5 -I{} bash -c 'x={}; ../SWFRecomp-CC-history/SWFRecompDocs/plans/session31-fanout-reports/coord-scripts/irow.sh ruffle-tests/tests/swfs/${x%%:*} ${x#*:}'
