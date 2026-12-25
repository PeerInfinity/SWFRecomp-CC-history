#!/usr/bin/env python3
"""AVM1 BitmapData.draw and scrollRect. Clip `c` (blue 60 x 50, a red 12 x 14 box at (20, 12)) stands in
the holder `h` and is cropped to 37 x 26 at (5, 6). Trace, 80 x 70 bitmaps cleared to white, as hex pixels:
  own     draw(h.c): does the clip's own scrollRect move and crop it?
  parent  draw(h):   does a child's?
  under   draw(h.c.inner) of a drawn clip inside the scrolled one.
Points: (2,2) (16,8) (22,14) (36,25) (38,10) (50,40). Run from the root of SWFRecomp-CC."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, 'ruffle-tests/tests/swfs/regression/_lib')
import avm1asm as a

NEW_METHOD = a._rec(0x53)
prefix = a.define_shape_rect(1, 60, 50, (0, 102, 204)) + a.define_shape_rect(2, 12, 14, (204, 0, 0))
prefix += a.define_sprite(5, [a.place_object2(1, 2, tx=0, ty=0)])
prefix += a.define_sprite(3, [a.place_object2(1, 1, tx=0, ty=0) + a.place_object2(2, 5, name='inner', tx=20 * 20, ty=12 * 20)])
prefix += a.define_sprite(4, [a.place_object2(1, 3, name='c', tx=0, ty=0)])
clip = a.get_path('_root', 'h', 'c')
s = a.set_member(clip, 'scrollRect', a.push(26.0, 37.0, 6.0, 5.0, 4) + a.get_path('flash', 'geom') + a.push('Rectangle') + NEW_METHOD)
for name, src in (('own', ('_root', 'h', 'c')), ('parent', ('_root', 'h')), ('under', ('_root', 'h', 'c', 'inner'))):
    s += a.set_var('b', a.push(0xFFFFFF, False, 70, 80, 4) + a.get_path('flash', 'display') + a.push('BitmapData') + NEW_METHOD)
    s += a.call_method(a.get_var('b'), 'draw', a.get_path(*src))
    parts = [a.push(name)]
    for x, y in ((2, 2), (16, 8), (22, 14), (36, 25), (38, 10), (50, 40)):
        px = a.call_method(a.get_var('b'), 'getPixel', x, y, discard=False)
        parts += [a.push(' '), a.call_method(px, 'toString', 16, discard=False)]
    s += a.trace_expr(*parts)
a.swf_file(HERE / 'test.swf', [a.place_object2(1, 4, name='h', tx=0, ty=0) + a.do_action(s), b''], w=100, h=100, prefix=prefix)
