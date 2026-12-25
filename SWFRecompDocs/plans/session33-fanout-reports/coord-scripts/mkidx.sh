#!/bin/bash
# index.html for every built smoke page
S=/tmp/claude-1000/s/376031741925/scratchpad; for d in $S/smoke/web/*/; do k=$(basename $d); [ -f $d/$k.wasm ] && sed "s/{{TEST_NAME}}/$k/g" ~/CC/SWFRecomp-CC/SWFRecomp/wasm_wrappers/index_template_graphics.html > $d/index.html && echo "$k $(stat -c %s $d/$k.wasm)"; done
