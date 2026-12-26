#!/usr/bin/env python3
"""Steps of curves at HIGH. make_probes.py <repo root> <output dir>
Black on white, 1000 x 1000, movie versions 8 and 13 (edges by the version of the root), drawn with the AVM1 drawing API in one clip each.
circles_*: a circle of 8 quadratics (control points in whole twips), radii 200, 300, 400, 500, 800 twips (rows; 10 to 40 px), each at 10
  places: its centre is moved by (2 i, 0) twips in the first row of a radius and by (0, 2 i) in the second, i = 0 .. 9.
one_*: a single quadratic from (0, 0) by its control point to its end, closed by straight lines to the left: 16 different curves
  (rows; CURVES), each moved by (k, 0) and then (0, k) twips, k = 0, 3, 5, 7, 10, 13, 15, 17."""
import math, struct, sys
from pathlib import Path
R, O = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
sys.path.insert(0, str(R / 'ruffle-tests/tests/swfs/regression/_lib'))
import avm1asm as A
from avm1asm import call_method as call, get_path as path, set_member
CURVES = [((300, 0), (300, 300)), ((0, 300), (300, 300)), ((200, 100), (300, 300)), ((100, 200), (300, 300)), ((400, 150), (0, 300)), ((200, 150), (0, 300)),
          ((500, 100), (100, 400)), ((50, 200), (0, 400)), ((166, 0), (283, 117)), ((166, 283), (0, 400)), ((331, 0), (565, 234)), ((117, 117), (117, 283)),
          ((333, 77), (411, 401)), ((7, 311), (413, 397)), ((250, 200), (250, 400)), ((600, 200), (200, 420))]


def px(t):
    v = t / 20
    return int(v) if v == int(v) else v


n = 0


def clip(ops, x, y):
    global n
    n += 1
    c = 'c%d' % n
    s = call(path('_root'), 'createEmptyMovieClip', c, n)
    P = path('_root', c)
    s += call(P, 'beginFill', 0, 100)
    for o in ops:
        s += call(P, {2: 'lineTo', 4: 'curveTo', 3: 'moveTo'}[len(o)], *(px(v) for v in o[:2] if len(o) != 4), *(px(v) for v in (o if len(o) == 4 else ())))
    return s + call(P, 'endFill') + set_member(P, '_x', px(x)) + set_member(P, '_y', px(y))


def circle(r):
    pt = lambda a, q: (round(q * math.cos(a)), round(q * math.sin(a)))
    k = r / math.cos(math.pi / 8)
    ops = [pt(0, r) + (0,)]
    for i in range(8):
        ops.append(pt((i + .5) * math.pi / 4, k) + pt((i + 1) * math.pi / 4, r))
    return ops


def circles():
    s, y = b'', 0
    for r in (200, 300, 400, 500, 800):
        for ax in (0, 1):
            y += r + 60
            for i in range(10):
                s += clip(circle(r), 1000 + 1900 * i + (0 if ax else 2 * i), y + (2 * i if ax else 0))
            y += r + 40
    print('circles end at', y / 20)
    return s


def one():
    s = b''
    for i, (c, e) in enumerate(CURVES):
        for j in range(16):
            k = (0, 3, 5, 7, 10, 13, 15, 17)[j % 8]
            s += clip([(200, 0, 0), (200 + c[0], c[1], 200 + e[0], e[1]), (0, e[1]), (0, 0)], 200 + 1220 * j + (k if j < 8 else 0), 200 + 1200 * i + (k if j >= 8 else 0))
    return s


for name, f in (('circles', circles), ('one', one)):
    n = 0
    s = f()
    for v in (8, 13):
        d = O / ('%s_v%d' % (name, v))
        d.mkdir(parents=True, exist_ok=True)
        # several DoActions: one record holds at most 65535 bytes of a branch, not of a tag, but keep them small
        A.swf_file(d / 'test.swf', [A.do_action(set_member(path('_root'), '_quality', 'HIGH') + s + A.trace_str('ok') + A.STOP)], w=1000, h=1000, version=v)
        (d / 'test.toml').write_text('num_ticks = 1\n\n[image_comparisons.output]\ntolerance = 0\n\n[player_options]\nwith_renderer = { optional = false, quality = "high" }\n')
        (d / 'output.txt').write_text('ok\n')
