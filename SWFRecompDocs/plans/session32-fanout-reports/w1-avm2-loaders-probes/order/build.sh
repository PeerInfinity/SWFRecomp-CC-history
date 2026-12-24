#!/bin/sh
# Coordinator box: needs the Flex SDK (MXMLC overrides its path).
cd "$(dirname "$0")" || exit 1
"${MXMLC:-$HOME/CC/flex-sdk/bin/mxmlc}" -omit-trace-statements=false -target-player=11.1 \
  -static-link-runtime-shared-libraries=true -default-size 200 150 \
  -default-frame-rate 24 -output test.swf LoadOrder.as
