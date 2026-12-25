#!/usr/bin/env python3
"""Fixture regression/avm2_draw_blurred_brush: test.swf from its Test.as (by hand, no compiler), and
output.expected.png from Flash Player 32's own pixels. Usage: make_blurred_brush.py <repo root> <capture>
<capture> = wave-2-captures/blur_brush/output.fp32-lnx.txt, "<quality> <blur> <passes> <row>: <ARGB> ..."."""
import re
import sys
from pathlib import Path
from PIL import Image
OUT = Path(sys.argv[1]) / 'ruffle-tests/tests/swfs/regression/avm2_draw_blurred_brush'
sys.path.insert(0, str(OUT.parent / '_lib'))
import abcasm  # noqa: E402
abcasm.OPS.update(rshift=0xA6, urshift=0xA7)
CASES = [(0, 1), (2, 3), (4, 1), (4, 3), (5, 3), (7.5, 2)]

img = Image.new('RGB', (204, 136))
for line in open(sys.argv[2]):
    g = re.match(r'(low|high) ([\d.]+) (\d+) (\d+): (.*)', line)
    if not g:
        continue
    col, row = CASES.index((float(g[2]), int(g[3]))), 68 * (g[1] == 'high') + int(g[4])
    px = [int(v, 16) for v in g[5].split()]
    assert len(px) == 34
    for x, v in enumerate(px):
        img.putpixel((col * 34 + x, row), (v >> 16 & 255, v >> 8 & 255, v & 255))
        img.putpixel((col * 34 + x, row + 34), (v >> 24,) * 3)
img.save(OUT / 'output.expected.png')

m = abcasm.Movie(version=15)
s = m.method('show', 3)
s.op('findpropstrict', 'flash.display.Bitmap').get(1).op('constructprop', 'flash.display.Bitmap', 1).op('coerce_a').set(4)
s.get(4).get(2).op('setproperty', 'x').get(4).get(3).op('setproperty', 'y')
s.get(0).get(4).op('callpropvoid', 'addChild', 1).op('returnvoid')
r = m.method('run', 4)                      # (blur, passes, x, y)
S, M, B, C, A, Y, X, P = range(5, 13)


def new(cls, *args):
    r.op('findpropstrict', cls)
    for a in args:
        a() if callable(a) else r.push(a)
    r.op('constructprop', cls, len(args))


new('flash.display.Sprite'); r.op('coerce_a').set(S)
new('flash.geom.Matrix'); r.op('coerce_a').set(M)
r.get(M).push(20).push(20).push(0).push(-10).push(-10).op('callpropvoid', 'createGradientBox', 5)
gfx = lambda: r.get(S).op('getproperty', 'graphics')
gfx().push('radial').push(0xffffff).push(0x0000ff).op('newarray', 2).push(1).push(0).op('newarray', 2)
r.push(0).push(255).op('newarray', 2).get(M).op('callpropvoid', 'beginGradientFill', 5)
gfx().push(0).push(0).push(10).op('callpropvoid', 'drawCircle', 3)
gfx().op('callpropvoid', 'endFill', 0)
r.get(1).op('iffalse', 'plain').get(S)
new('flash.filters.BlurFilter', lambda: r.get(1), lambda: r.get(1), lambda: r.get(2))
r.op('newarray', 1).op('setproperty', 'filters').at('plain')
for reg, transparent in ((B, True), (C, False), (A, False)):
    new('flash.display.BitmapData', 34, 34, transparent, 0); r.op('coerce_a').set(reg)
r.get(B).get(S)
new('flash.geom.Matrix', 1, 0, 0, 1, 17, 17); r.op('callpropvoid', 'draw', 2)
r.push(0).set(Y).loop('row').push(0).set(X).loop('px')
r.get(B).get(X).get(Y).op('callproperty', 'getPixel32', 2).op('convert_u').set(P)
r.get(C).get(X).get(Y).get(P).op('callpropvoid', 'setPixel', 3)
r.get(A).get(X).get(Y).get(P).push(24).op('urshift').push(0x010101).op('multiply').op('callpropvoid', 'setPixel', 3)
r.get(X).op('increment_i').set(X).get(X).push(34).op('iflt', 'px')
r.get(Y).op('increment_i').set(Y).get(Y).push(34).op('iflt', 'row')
r.get(0).get(C).get(3).get(4).op('callpropvoid', 'show', 3)
r.get(0).get(A).get(3).get(4).push(34).op('add').op('callpropvoid', 'show', 3).op('returnvoid')
c = m.iinit
for row, q in enumerate(('low', 'high')):
    c.get(0).op('getproperty', 'stage').push(q).op('setproperty', 'quality')
    for col, (blur, passes) in enumerate(CASES):
        c.get(0).push(float(blur) if blur % 1 else int(blur)).push(passes).push(col * 34).push(row * 68).op('callpropvoid', 'run', 4)
c.trace('ok')
m.save(OUT / 'test.swf', w=204, h=136)
