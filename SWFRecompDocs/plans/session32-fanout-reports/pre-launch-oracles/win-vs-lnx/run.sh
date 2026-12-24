#!/bin/bash
# FP32 Windows captures at LOW of image rows whose golden is not Linux FP32: a golden swap needs WIN == LNX. usage: run.sh <repo root>
D=$(cd "$(dirname "$0")" && pwd); cd "$1/ruffle-tests/tests/swfs"
for t in from_shumway/acid/acid-color-0 from_shumway/acid/acid-blend from_shumway/doubleAndRegister from_shumway/MaskTest from_shumway/acid/acid-gradient-2 from_shumway/acid/acid-gradient-0 from_shumway/gradient avm2/displayobject_opaque_background avm2/symbol_class_conflict visual/simple_shapes/masks visual/blend_modes/add visual/blend_modes/lighten visual/blend_modes/screen visual/blend_modes/subtract visual/blend_modes/difference visual/blend_modes/overlay visual/blend_modes/hardlight visual/blend_modes/invert; do
  n=${t//\//__}
  timeout 60 python3 "$1/tools/flash-oracle/run_image.py" $t --quality low -o $D/$n.lnx.png >/dev/null 2>&1
  timeout 90 python3 "$1/tools/flash-oracle/run_image.py" $t --quality low --windows -o $D/$n.win.png >/dev/null 2>&1
  echo "done $n"
done
