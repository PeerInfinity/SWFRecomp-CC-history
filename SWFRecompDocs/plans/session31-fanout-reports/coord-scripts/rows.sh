#!/bin/bash
# rows.sh suite/test ... : five at a time
cd ~/CC/SWFRecomp-CC; printf '%s\n' "$@" | xargs -P5 -I{} ../SWFRecomp-CC-history/SWFRecompDocs/plans/session31-fanout-reports/coord-scripts/runrow.sh {}
