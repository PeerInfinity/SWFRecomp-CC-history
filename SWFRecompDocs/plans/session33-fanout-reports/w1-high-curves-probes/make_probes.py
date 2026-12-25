#!/usr/bin/env python3
"""The two capture requests of s33 w1-high-curves. Usage, from the root of SWFRecomp-CC:
python3 <this file> <out dir> <dir of SWFRecomp-CC-history>. Writes
  arc_joins.swf        AVM2, 2400 x 1920, 160 x 160 cells, 15 x 12: one round join each of a
                       90 px pen that turns by 44 degrees (ONE arc); the first leg points at
                       2 * i degrees in cell i. Wanted at quality LOW and HIGH.
  turned_widths.swf    1140 x 1120, 76 x 70 cells: squares of 24 px whose outline is 40, 60, 100
                       and 200 twips wide, two rows each, turned by 0 to 87 degrees in steps
                       of 3; rows 0 to 7 without pixelHinting, 8 to 15 with. Wanted at HIGH."""
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, 'ruffle-tests/tests/swfs/regression/_lib')
sys.path.insert(0, sys.argv[2] + '/SWFRecompDocs/plans/n-stroke-snap-captures')
from abcasm import Movie  # noqa: E402
import probe  # noqa: E402

OUT = Path(sys.argv[1])


def arc_joins():
    m = Movie(version=15)
    c = m.iinit
    c.get(0).op('getproperty', 'graphics').op('coerce_a').set(1)
    c.get(1)
    for v in (90, 0, 1, False, 'normal', 'none', 'round'):
        c.push(v)
    c.op('callpropvoid', 'lineStyle', 7)
    for i in range(180):
        x, y = 160 * (i % 15) + 80, 160 * (i // 15) + 80
        a, b = math.radians(2 * i), math.radians(2 * i + 44)
        for name, px, py in (('moveTo', x - round(30 * math.cos(a)), y - round(30 * math.sin(a))),
                             ('lineTo', x, y),
                             ('lineTo', x + round(30 * math.cos(b)), y + round(30 * math.sin(b)))):
            c.get(1).push(px).push(py)
            c.op('callpropvoid', name, 2)
    c.trace('ok')
    m.save(OUT / 'arc_joins.swf', w=2400, h=1920)


def turned_widths():
    items = []
    for r, lw in enumerate((40, 60, 100, 200) * 2):
        for k in range(30):
            a = math.radians(3 * k)
            co, si = math.cos(a), math.sin(a)
            x, y = 76 * (k % 15) + 38 - 12 * (co - si), 70 * (2 * r + k // 15) + 35 - 12 * (si + co)
            items.append(dict(lw=lw, rw=24, rh=24, m=[co, si, -si, co, round(20 * x) + 3, round(20 * y) + 3],
                              v=4, hint=int(r >= 4), label=f'a={3 * k}'))
    probe.build(dict(w=1140, h=1120, items=items), OUT / 'tmp')
    (OUT / 'tmp/test.swf').rename(OUT / 'turned_widths.swf')
    for f in (OUT / 'tmp').iterdir():
        f.unlink()
    (OUT / 'tmp').rmdir()


arc_joins()
turned_widths()
