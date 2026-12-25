#!/bin/bash
# bis.sh <commit|upold>: edittext_selection_color with pictures from that worktree, on a copy of the test
S=/tmp/claude-1000/s/606223037741/scratchpad; export DAWN_INSTALL=~/CC/dawn-install; c=$1; b=$S/wb-$c; [ $c = upold ] && b=$S/wt-upold
mkdir -p $S/bisd_$c/edittext; cp -r ~/CC/SWFRecomp-CC/ruffle-tests/tests/swfs/visual/edittext/edittext_selection_color $S/bisd_$c/edittext/
[ -x $b/SWFRecomp/build/SWFRecomp ] || (cd $b/SWFRecomp/build && cmake .. >/dev/null && cmake --build . -j4 2>&1 | tail -1)
python3 $b/ruffle-tests/verify_output.py --tests-dir=$S/bisd_$c --test=edittext/edittext_selection_color --mode=graphics --recompile --images --image-out-dir=$S/bisd_$c/png > $S/bis_$c.txt 2>&1
echo "$c $(grep -oE '\[image:flash__flash.unf[^]]*\] [A-Z]+ - .{60}' $S/bis_$c.txt || tail -2 $S/bis_$c.txt)"
