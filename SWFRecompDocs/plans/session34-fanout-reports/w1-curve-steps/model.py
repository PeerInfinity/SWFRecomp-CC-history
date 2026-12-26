#!/usr/bin/env python3
"""Offline model of Flash's curve steps for roots up to version 12, checked against six captures.
usage: python3 model.py <repo root> <history repo root>     prints wrong px per capture (all 0 for 'new' at HIGH and LOW)
read_rows() gets each curve's edge on every quarter row out of one_v8: its picture is the same at every offset, so four
offsets in y give four sums of four rows each, and these can be solved one row after the other."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT, HIST = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path.insert(0, str(ROOT / 'ruffle-tests/tests/swfs/regression/_lib'))
import curve_steps as scenes  # noqa: E402

PLANS = HIST / 'SWFRecompDocs/plans'
CIRC = PLANS / 'session34-fanout-reports/pre-launch-oracles/circles'
MANY = PLANS / 'session33-fanout-reports/wave-5-captures/w5-version-edges'
ONE = 65536


def new(c, e):   # (x, y) in 16.16 after the first step at or below each row, and the point before it
    n = 2 * e[1]
    dt = (1 << 24) // n
    dt2 = (dt * dt + (1 << 23)) >> 24
    (vx, ax), (vy, ay) = ((2 * c[k] * dt, 2 * (e[k] - 2 * c[k]) * dt2) for k in (0, 1))
    return walk(e[1], vx, ax, vy, ay, lambda v: v >> 8)


def old(c, e):   # session 33
    dt = (1 << 30) // (2 * e[1])
    (vx, ax), (vy, ay) = ((2 * c[k] * ONE, (2 * (e[k] - 2 * c[k]) * ONE * dt) >> 30) for k in (0, 1))
    return walk(e[1], vx, ax, vy, ay, lambda v: v * dt >> 30)


def walk(h, vx, ax, vy, ay, cut):
    x = y = i = 0
    a = (0, 0)
    for r in range(h):
        if y < r * ONE:
            a = (x, y)
            while y < r * ONE and i < 2 * h + 2:
                x += cut(vx); y += cut(vy); vx += ax; vy += ay; i += 1
        yield r, x, y, a


def div(a, b):
    return abs(a) // b * (1 if a >= 0 else -1)


def edge(step, p, c, e, strip):   # sub-pixel (HIGH) or pixel (LOW; strip = height of one of 16 strips) on each row
    if e[1] - p[1] > 256 or abs(e[0] - p[0]) > 256:
        raise ValueError('needs the halving of lqs_bent')
    for r, x, y, a in step((c[0] - p[0], c[1] - p[1]), (e[0] - p[0], e[1] - p[1])):
        row = p[1] + r
        if strip and r and y and row < 16 * strip and row % strip == 0:
            x = div(x << 16, y) * r
        elif strip and y > a[1]:
            x = a[0] + (div((x - a[0]) << 16, y - a[1]) * (r * ONE - a[1]) >> 16)
        yield row, p[0] + (x + ONE // 2 >> 16)


def paint(outlines, W, H, step, strip=0):
    g = np.zeros((H, W), np.uint8)
    for ops in outlines:
        rows = {}
        pts = ops + [ops[0][:2]]
        p = pts[0][:2]
        for o in pts[1:]:
            q = o[-2:]
            a, b = (p, q) if p[1] < q[1] else (q, p)
            if len(o) == 4 and abs((p[0] - 2 * o[0] + q[0]) // 2) + abs((p[1] - 2 * o[1] + q[1]) // 2) > 1:
                for r, x in edge(step, a, o[:2], b, strip):
                    rows.setdefault(r, []).append(x)
            elif a[1] != b[1]:
                s = div((b[0] - a[0]) << 16, b[1] - a[1])
                for r in range(a[1], b[1]):
                    rows.setdefault(r, []).append(a[0] + (s * (r - a[1]) + ONE // 2 >> 16))
            p = q
        for r, xs in rows.items():
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                g[r, a:b] = 1
    return g


def quarter(ops, X, Y):   # twips -> quarter px, points and place rounded on their own
    q = lambda v: int(np.rint(v / 5))
    out = []
    for o in ops:
        o = o[:2] if len(o) == 3 else o
        out.append(tuple(q(v) + q(Y if i & 1 else X) for i, v in enumerate(o)))
    return out


def many(scale, height=600):
    s = lambda *v: tuple(scale * t for t in v)
    for x, y, h, w, cx, cy in scenes.curves():
        if y + 50 <= height:
            a = x + 20
            yield [s(x + 1, y), s(a, y), s(a + cx, y + cy, a + w, y + h), s(x + 1, y + h)]


def flash(p):
    return 255 - np.array(Image.open(p).convert('L')).astype(int)


def read_rows(i):   # edge of curve i in quarter px from its own left side, row by row
    c = np.rint(flash(CIRC / 'one_v8/flash.png') / 16).astype(int)
    top, S = 10 + 60 * i, {}
    for j, ph in ((8, 0), (9, 1), (12, 2), (13, 3)):
        for p in range(-2, 24):
            S[4 * p - ph] = int(c[max(top + p, 0), 8 + 61 * j:67 + 61 * j].sum())
    w = {}
    for s in range(-3, int(np.rint(scenes.CURVES[i][1][1] / 5)) - 3):
        w[s + 3] = S[s] - w.get(s, 0) - w.get(s + 1, 0) - w.get(s + 2, 0)
    return [w[r] for r in range(len(w))]


def main():
    cover = lambda g: g.reshape(g.shape[0] // 4, 4, -1, 4).sum((1, 3))
    print('curve 0, edge per quarter row:', read_rows(0)[:16], '...')
    for name in ('one', 'circles'):
        gold = np.rint(flash(CIRC / (name + '_v8') / 'flash.png') / 16)
        shapes = [quarter(*c) for c in scenes.clips(name)]
        print(name, 'HIGH', {f.__name__: int((cover(paint(shapes, 4000, 4000, f)) != gold).sum()) for f in (old, new)})
    gold = np.rint(flash(MANY / 'curves_avm1.direct_high.png') / 16)
    print('240 curves HIGH', {f.__name__: int((cover(paint(many(4), 3200, 2400, f)) != gold).sum()) for f in (old, new)})
    for n, h in [('curves_avm1', 600)] + [('strips_avm1_h%d' % h, h) for h in (150, 200, 250, 300, 400)]:
        gold = flash(MANY / (n + '.direct.png')) > 127
        print(n, 'LOW', {f.__name__: int((paint(many(1, h), 800, h, f, h // 16) != gold).sum()) for f in (old, new)})


if __name__ == '__main__':
    main()
