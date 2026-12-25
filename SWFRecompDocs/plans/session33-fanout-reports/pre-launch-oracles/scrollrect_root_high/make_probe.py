#!/usr/bin/env python3
"""As regression/lowq_scrollrect_crop, but the clips stand on the ROOT timeline (quality HIGH): 32 clips, turned by 0 to 350 degrees,
unscaled, scaled 1.5 x 0.75, at whole px and at fractions of a px. The crop of a
turned clip has slanted edges. Writes test.swf next to this file."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, 'ruffle-tests/tests/swfs/regression/_lib')  # run from the root of SWFRecomp-CC
import avm1asm as a

NEW_METHOD = a._rec(0x53)
ANGLES = [0, 5, 17, 30, 45, 71, 90, 100, 123, 180, 200, 225, 250, 270, 301, 350]


def cell(i):
    name = 'c%d' % i
    clip = a.get_path('_root', name)
    x, y = 80 + 140 * (i % 8), 80 + 140 * (i // 8)
    big = i >= 16
    code = b''
    for prop, v in (('_x', x + (0.35 if big else 0.0)), ('_y', y + (0.6 if big else 0.0)),
                    ('_xscale', 150.0 if big else 100.0), ('_yscale', 75.0 if big else 100.0),
                    ('_rotation', float(ANGLES[i % 16]))):
        code += a.set_member(clip, prop, v)
    rect = (a.push(26.0, 37.0, 6.0, 5.0, 4) + a.get_path('flash', 'geom')
            + a.push('Rectangle') + NEW_METHOD)
    return code + a.set_member(clip, 'scrollRect', rect)


prefix = a.define_shape_rect(1, 60, 50, (0, 102, 204)) + a.define_shape_rect(2, 12, 14, (204, 0, 0))
prefix += a.define_sprite(3, [a.place_object2(1, 1, tx=0, ty=0) + a.place_object2(2, 2, tx=20 * 20, ty=12 * 20)])
cells = b''.join(a.place_object2(10 + i, 3, name='c%d' % i, tx=0, ty=0) for i in range(32))
frame = cells
script = a.push('_quality', 'HIGH') + a.SET_VARIABLE
script += b''.join(cell(i) for i in range(32)) + a.trace_expr(a.get_path('_root', 'c0', 'scrollRect'))
a.swf_file(HERE / 'test.swf', [frame + a.do_action(script), b''], w=1140, h=580, prefix=prefix)
