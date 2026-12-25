#!/usr/bin/env python3
"""The capture request of s33 w2-arc-joins. From the root of SWFRecomp-CC: python3 <this file>
Writes sine_table_90.swf next to itself (AVM2, frame 1, wanted at quality HIGH): 3840 x 2400,
24 x 15 cells of 160 px, one round join each of a 90 px pen that turns by 44 degrees (ONE arc).
The first leg points at i / 4 degrees in cell i, so the control points read nearly every entry
of Flash's quarter-degree sine table, and the last bit of its rounding."""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, 'ruffle-tests/tests/swfs/regression/_lib')
from abcasm import Movie  # noqa: E402

OUT = Path(__file__).resolve().parent


def begin():
    m = Movie(version=15)
    c = m.iinit
    c.get(0).op('getproperty', 'graphics').op('coerce_a').set(1)
    return m, c


def style(c, w, caps, joints):
    c.get(1)
    for v in (w, 0, 1, False, 'normal', caps, joints):
        c.push(v)
    c.op('callpropvoid', 'lineStyle', 7)


def path(c, pts):
    for k, (x, y) in enumerate(pts):
        c.get(1).push(x).push(y)
        c.op('callpropvoid', 'lineTo' if k else 'moveTo', 2)


def sine_table(w):
    m, c = begin()
    style(c, w, 'none', 'round')
    for i in range(360):
        x, y = 160 * (i % 24) + 80, 160 * (i // 24) + 80
        a, b = math.radians(i / 4), math.radians(i / 4 + 44)
        q = lambda v: round(20 * v) / 20
        path(c, [(q(x - 30 * math.cos(a)), q(y - 30 * math.sin(a))), (x, y),
                 (q(x + 30 * math.cos(b)), q(y + 30 * math.sin(b)))])
    c.trace('ok')
    m.save(OUT / f'sine_table_{w}.swf', w=3840, h=2400)


sine_table(90)
