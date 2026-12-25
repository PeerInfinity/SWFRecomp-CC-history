#!/usr/bin/env python3
"""The two AVM2 capture requests of s32 w3-lowq-residues. Usage, from the root of
SWFRecomp-CC: python3 <this file> <out dir>. Writes low_turned_bitmap.swf and
low_wide_joins.swf; both set stage.quality = "low" themselves."""
import math
import sys
from pathlib import Path

sys.path.insert(0, 'ruffle-tests/tests/swfs/regression/_lib')
from abcasm import Movie  # noqa: E402

OUT = Path(sys.argv[1])


def start():
    m = Movie(version=15)
    c = m.iinit
    c.get(0).op('getproperty', 'stage').push('low').op('setproperty', 'quality')
    return m, c


def turned_bitmap():
    """640 x 520, 160 x 160 cells. A 48 x 48 BitmapData whose every pixel differs from
    its neighbours, scaled by 2, as a turned Bitmap. Columns: rotationY 40, rotationX 50,
    rotation 25 with rotationY 30, rotationY 40 at x + .4, y + .3. Rows: smoothing off;
    smoothing on; smoothing off, the Bitmap in a turned Sprite."""
    m, c = start()
    bd = 'flash.display.BitmapData'
    BD, X, Y, B, S = 1, 2, 3, 4, 5
    c.op('findpropstrict', bd).push(48).push(48).push(False).push(0)
    c.op('constructprop', bd, 4).op('coerce_a').set(BD)
    c.push(0).set(Y).op('jump', 'ty').loop('ly')
    c.push(0).set(X).op('jump', 'tx').loop('lx')
    c.get(BD).get(X).get(Y)                                # 0xRRGGBB: 5 x, 5 y, checker
    c.get(X).push(5).op('multiply').push(65536).op('multiply')
    c.get(Y).push(5).op('multiply').push(256).op('multiply').op('add')
    c.get(X).get(Y).op('add').push(1)
    c.b.append(0xA8)                                       # bitand
    c.push(255).op('multiply').op('add').op('convert_u')
    c.op('callpropvoid', 'setPixel', 3)
    c.get(X).op('increment_i').op('convert_i').set(X)
    c.at('tx').get(X).push(48).op('iflt', 'lx')
    c.get(Y).op('increment_i').op('convert_i').set(Y)
    c.at('ty').get(Y).push(48).op('iflt', 'ly')
    turns = [dict(rotationY=40), dict(rotationX=50), dict(rotation=25, rotationY=30), dict(rotationY=40)]
    for r in range(3):
        for k, turn in enumerate(turns):
            c.op('findpropstrict', 'flash.display.Bitmap').get(BD).push('auto').push(r == 1)
            c.op('constructprop', 'flash.display.Bitmap', 3).op('coerce_a').set(B)
            for p in ('scaleX', 'scaleY'):
                c.get(B).push(2).op('setproperty', p)
            obj = B
            if r == 2:
                c.op('findpropstrict', 'flash.display.Sprite').op('constructprop', 'flash.display.Sprite', 0)
                c.op('coerce_a').set(S)
                c.get(S).get(B).op('callpropvoid', 'addChild', 1)
                obj = S
            f = k == 3
            for p, v in dict(turn, x=160 * k + 30 + (0.4 if f else 0), y=160 * r + 30 + (0.3 if f else 0)).items():
                c.get(obj).push(v).op('setproperty', p)
            c.get(0).get(obj).op('callpropvoid', 'addChild', 1)
    c.trace('ok')
    m.save(OUT / 'low_turned_bitmap.swf', w=640, h=520)


def wide_joins():
    """2400 x 2000. Rows 0 to 3 (y 0 to 1599), 400 x 400 cells: round joins without caps,
    widths 80, 120, 160, 200; turns of 51 to 81 degrees (two arcs) in columns 0 to 2 and
    of 95 to 129 degrees (three arcs) in columns 3 to 5; the first leg turns too.
    Below, 50 x 50 cells: curves 4 px wide over a chord of 4, 6, 8, 9 px (rows) whose
    second difference is 8.5 to 15.5 px, twice, straight and slanted: where Flash
    starts to halve a small curve (ours: more than 12 px)."""
    m, c = start()
    G = 1
    c.get(0).op('getproperty', 'graphics').op('coerce_a').set(G)

    def style(w):
        c.get(G)
        for v in (w, 0, 1, False, 'normal', 'none', 'round'):
            c.push(v)
        c.op('callpropvoid', 'lineStyle', 7)

    def call(name, *a):
        c.get(G)
        for v in a:
            c.push(float(v) if v != int(v) else int(v))
        c.op('callpropvoid', name, len(a))

    for r, w in enumerate((80, 120, 160, 200)):
        style(w)
        for k, turn in enumerate((51, 66, 81, 95, 112, 129)):
            x, y = 400 * k + 200, 400 * r + 200
            a = math.radians(7 + 23 * r + 31 * k)
            b = a + math.radians(turn)
            call('moveTo', x - round(90 * math.cos(a)), y - round(90 * math.sin(a)))
            call('lineTo', x, y)
            call('lineTo', x + round(90 * math.cos(b)), y + round(90 * math.sin(b)))
    style(4)
    for r in range(8):
        chord = (4, 6, 8, 9)[r % 4]
        for k in range(29):
            x, y, bend = 50 * k + 20, 1610 + 48 * r, 8.5 + 0.25 * k
            slant = 3 if r >= 4 else 0
            # second difference (0 - 2 cx + chord, 0 - 2 cy + slant) = (0, -bend)
            call('moveTo', x, y)
            call('curveTo', x + chord / 2, y + (slant + bend) / 2, x + chord, y + slant)
    c.trace('ok')
    m.save(OUT / 'low_wide_joins.swf', w=2400, h=2000)


turned_bitmap()
wide_joins()
