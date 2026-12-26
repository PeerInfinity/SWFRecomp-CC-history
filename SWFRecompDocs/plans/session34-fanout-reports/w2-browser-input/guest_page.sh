#!/bin/bash
# guest_page.sh <repo root> <host dir> <C of the movie (gen_<movie> of input_probe/build.sh; for AVM2 tests/<movie>)> <new page dir>
# A page of docs/recompiler's host and guest for input_probe/run.js, with the guest compiled by
# emsdk's clang in place of the one that runs in the browser (110 MB, not to be had here).
# Flags are those of docs/recompiler/pipeline_graphics.js.
set -euo pipefail
ROOT="$1"; HOST="$2"; GEN="$3"; OUT="$4"
W="${ROOT}/SWFRecomp/wasm_wrappers"; RT="${ROOT}/SWFModernRuntime"
source "${ROOT}/emsdk/emsdk_env.sh" >/dev/null 2>&1
mkdir -p "$OUT/c/shim"
NAME=graphics_host; DEF=()
if [ -d "$GEN/RecompiledABC" ]; then   # AVM2: the test directory itself, the host built with AVM2=1
    NAME=graphics_host_avm2; DEF=(-DSWF_AVM2 "-I$RT/include/avm2")
    cp "$GEN"/Recompiled*/*.[ch] "$OUT/c/"
else
    cp "$GEN"/{constants,draws,script_defs,tagMain}.c "$GEN"/script_[0-9]*.c "$GEN"/*.h "$OUT/c/"
fi
cp "$W"/{guest_main_graphics.c,bridge_globals.c,bridge_globals.h} "$OUT/c/"
[ -f "$GEN/data_registry.c" ] && cp "$GEN/data_registry.c" "$OUT/c/"
cp "$W/guest_setjmp_shim.h" "$OUT/c/shim/setjmp.h"
cp "$RT"/lib/c-hashmap/map.h "$RT"/lib/o1heap/o1heap.h "$RT"/src/actionmodern/unicode_case_tables.h "$OUT/c/"
cd "$OUT/c"
# clang's own libc has these two, the host does not export them
cat > libc_two.c <<'C'
unsigned long strlen(const char* s) { const char* e = s; while (*e) e++; return e - s; }
int strcmp(const char* a, const char* b) { while (*a && *a == *b) a++, b++; return *(unsigned char*) a - *(unsigned char*) b; }
C
sed -i -E 's/extern\s+(ActionVar|int)\s+(g_override_this|g_override_this_set|quit_swf|catch_up_mode|g_tag_skip_mode)\s*;//g' *.c
for f in *.c; do
    emcc -c "$f" -o "${f%.c}.o" -DDYNAMIC_GUEST "${DEF[@]}" -DHIGH_SCAN=2 -std=gnu2x -include string.h -include strings.h -Ishim -I. \
        -I"$RT/include" -I"$RT/include/actionmodern" -I"$RT/include/libswf" -I"$RT/include/memory" \
        -O1 -w -fno-strict-aliasing -matomics -mbulk-memory -fno-builtin
done
"$EMSDK/upstream/bin/wasm-ld" --import-memory --shared-memory --max-memory=2147483648 --export-table --global-base=65536 \
    --no-stack-first --allow-undefined --export-all --no-entry -z stack-size=8388608 *.o -o ../guest.wasm
cd ..
cp "$HOST/$NAME.js" "$HOST/$NAME.wasm" "$ROOT/docs/recompiler/guest_loader.js" .
cat > index.html <<'HTML'
<!DOCTYPE html><button id="btn-run">run</button><canvas id="canvas" width="300" height="200" tabindex="0"></canvas>
<script type="module">
import { runGuest } from "./guest_loader.js";
const log = t => console.log(t);
document.getElementById("btn-run").onclick = async () => {
    const guestBytes = new Uint8Array(await (await fetch("guest.wasm")).arrayBuffer());
    runGuest({ guestBytes, hostDir: "./", canvas: document.getElementById("canvas"), log, setStatus: log });
};
</script>
HTML
echo "BUILT $OUT"
