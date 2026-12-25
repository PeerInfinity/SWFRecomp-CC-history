#!/bin/sh
# Build the three probes (*.swf is not tracked). Coordinator box: needs the Flex SDK (MXMLC overrides its path).
cd "$(dirname "$0")" || exit 1
python3 make_children.py
cp unload/c.swf localconnection_loader/
for p in unload/UnloadProbe localconnection/LcProbe localconnection_loader/LcLoader; do
  "${MXMLC:-$HOME/CC/flex-sdk/bin/mxmlc}" -omit-trace-statements=false -target-player=11.1 \
    -static-link-runtime-shared-libraries=true -default-size 200 150 \
    -default-frame-rate 24 -output "$(dirname $p)/test.swf" $p.as || exit 1
done
