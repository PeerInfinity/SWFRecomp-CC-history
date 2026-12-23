#!/bin/bash
# Build both probes (AS3, mxmlc). Usage: MXMLC=<flex-sdk>/bin/mxmlc ./build_swf.sh
set -euo pipefail
cd "$(dirname "$0")"
MXMLC="${MXMLC:-$HOME/CC/flex-sdk/bin/mxmlc}"
for d in rotation_nan_probe thick_stroke_hit_probe; do
	"${MXMLC}" -omit-trace-statements=false \
	    -target-player=11.1 -static-link-runtime-shared-libraries=true \
	    -default-size 550 400 -default-frame-rate 30 \
	    -output "$d/test.swf" "$d/Test.as"
done
