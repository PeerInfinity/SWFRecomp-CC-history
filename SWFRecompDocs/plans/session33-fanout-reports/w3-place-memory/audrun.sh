#!/bin/bash
# audrun.sh LIST OUTDIR LO HI
W=$(cd "$(dirname "$0")" && pwd); mkdir -p $2   # TREE = the checkout, ROWS = its tests/swfs; build libaud.so first (aud.c)
export AUD_DIR=$W AUD_OUT=$2/audit_$3 LD_PRELOAD=${LIBAUD:-$W/libaud.so} SWF_CLIP_SWEEP=1
export SWFRECOMP_EXTRA_DEFINES="-DSWF_CLIP_SWEEP_AUDIT -DHEAP_PASSTHROUGH -g1 -fno-omit-frame-pointer -fno-optimize-sibling-calls"
python3 $W/leg.py $TREE $1 $2 no-graphics $3 $4
