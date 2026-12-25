#!/usr/bin/env python3
"""radial_spread.swf without a compiler. Usage: make_radial_spread.py <repo root> [out.swf]
The cells and the angle (in double, as angle * PI / 180) are read from radial_spread.as."""
import math
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(sys.argv[1]) / 'ruffle-tests/tests/swfs/regression/_lib'))
import abcasm  # noqa: E402
abcasm.OPS.update(bitand=0xA8)
src = (HERE / 'radial_spread.as').read_text()
CELLS = [eval(x) for x in re.findall(r'\["(?:radial|linear)", [^\]]*\]', src)]
assert len(CELLS) == 16

m = abcasm.Movie(version=15)
run = m.method('run', 3)                      # (bitmap, spread, cell)
B, P, I, Y, X, O = 1, 2, 3, 4, 5, 6
run.push(0).set(Y)
run.loop('row')
run.push('').op('coerce_s').set(O).push(0).set(X)
run.loop('px')
run.get(O)
run.get(B).get(X).get(Y).op('callproperty', 'getPixel', 2).push(255).op('bitand').push(256).op('add').op('convert_i')
run.push(16).op('callproperty', 'AS3:toString', 1).push(1).op('callproperty', 'AS3:substr', 1)
run.op('add').op('coerce_s').set(O)
run.get(X).op('increment_i').set(X).get(X).push(96).op('iflt', 'px')
run.trace(lambda: run.get(P), lambda: run.get(I), lambda: run.get(Y).push(': ').op('add').get(O).op('add'))
run.get(Y).op('increment_i').set(Y).get(Y).push(8).op('iflt', 'row')
run.op('returnvoid')

c = m.iinit
G, S, D = 1, 2, 3
for spread in ('pad', 'reflect', 'repeat'):
    for i, (kind, w, h, deg, tx, ty, focal, *mat) in enumerate(CELLS):
        c.op('findpropstrict', 'flash.geom.Matrix').op('constructprop', 'flash.geom.Matrix', 0).op('coerce_a').set(G)
        c.op('findpropstrict', 'flash.display.Shape').op('constructprop', 'flash.display.Shape', 0).op('coerce_a').set(S)
        c.get(G).push(w).push(h).push(deg * math.pi / 180).push(tx).push(ty).op('callpropvoid', 'createGradientBox', 5)
        c.get(S).op('getproperty', 'graphics').push(kind)
        c.push(0).push(255).op('newarray', 2).push(1).push(1).op('newarray', 2).push(0).push(255).op('newarray', 2)
        c.get(G).push(spread).push('rgb').push(focal).op('callpropvoid', 'beginGradientFill', 8)
        c.get(S).op('getproperty', 'graphics').push(-200).push(-200).push(400).push(400).op('callpropvoid', 'drawRect', 4)
        c.get(S).op('getproperty', 'graphics').op('callpropvoid', 'endFill', 0)
        c.op('findpropstrict', 'flash.display.BitmapData').push(96).push(8).push(False).push(0xFFFFFF)
        c.op('constructprop', 'flash.display.BitmapData', 4).op('coerce_a').set(D)
        c.get(D).get(S).op('findpropstrict', 'flash.geom.Matrix')
        for v in mat:
            c.push(v)
        c.op('constructprop', 'flash.geom.Matrix', 6).op('callpropvoid', 'draw', 2)
        c.get(0).get(D).push(spread).push(i).op('callpropvoid', 'run', 3)
c.trace('ok')
m.save(sys.argv[2] if len(sys.argv) > 2 else HERE / 'radial_spread.swf')
