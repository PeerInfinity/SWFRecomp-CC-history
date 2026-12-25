#!/usr/bin/env python3
"""renderingMode="cff" where the surface has an alpha, and a coloured ink with an alpha.

Regenerate (needs the downloaded mirrors): python3 create_test_swf.py
Rows 1 to 5: red, white, 0x666666, green, blue. "ToTaL aeos" at 30 px, five columns of 200 px:
1. draw() into a transparent empty bitmap, shown on black
2. draw() into an opaque bitmap of 0x404040
3. blendMode = LAYER   4. cacheAsBitmap = true   5. a GlowFilter (0 px, strength 0), all three on black
Rows 6 to 10: the same colours at alpha 0.5: column 1 on white, column 2 on a Bitmap of 0x404040.
"""
import struct
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'textline_shaping'))
import create_test_swf as probe  # noqa: E402  (textline_shaping's; it writes its own test.swf again)

COLORS = [0xFF0000, 0xFFFFFF, 0x666666, 0x00FF00, 0x0000FF]
FTE = 'flash.text.engine.'
m = probe.Movie(version=15)
c = m.iinit
c.get(0).op('getproperty', 'stage').push('low').op('setproperty', 'quality')
c.get(0).op('getproperty', 'stage').push('noScale').op('setproperty', 'scaleMode')


def bitmap(local, x, y, h, transparent, fill):
    """A new 200 x h bitmap in `local`, on the stage."""
    c.op('findpropstrict', 'flash.display.BitmapData').push(200).push(h).push(transparent).push(fill)
    c.op('constructprop', 'flash.display.BitmapData', 4).op('coerce_a').set(local)
    c.op('findpropstrict', 'flash.display.Bitmap').get(local).op('constructprop', 'flash.display.Bitmap', 1)
    c.op('coerce_a').set(9)
    c.get(9).push(x).op('setproperty', 'x')
    c.get(9).push(y).op('setproperty', 'y')
    c.get(0).get(9).op('callpropvoid', 'addChild', 1)


def line(color, x, y, show=True):
    """A new line in local 5."""
    c.op('findpropstrict', FTE + 'FontDescription').push('Exo2').push('normal').push('normal').push('embeddedCFF')
    c.op('constructprop', FTE + 'FontDescription', 4).op('coerce_a').set(1)
    c.op('findpropstrict', FTE + 'ElementFormat').get(1).push(30).push(color)
    c.op('constructprop', FTE + 'ElementFormat', 3).op('coerce_a').set(2)
    c.op('findpropstrict', FTE + 'TextElement').push('ToTaL aeos').get(2).op('constructprop', FTE + 'TextElement', 2)
    c.op('coerce_a').set(3)
    c.op('findpropstrict', FTE + 'TextBlock').get(3).op('constructprop', FTE + 'TextBlock', 1).op('coerce_a').set(4)
    c.get(4).push(None).push(10000).op('callproperty', 'createTextLine', 2).op('coerce_a').set(5)
    c.get(5).push(x).op('setproperty', 'x')
    c.get(5).push(y).op('setproperty', 'y')
    if show:
        c.get(0).get(5).op('callpropvoid', 'addChild', 1)


for x in (0, 400, 600, 800):
    bitmap(6, x, 0, 160, False, 0)
bitmap(6, 0, 0, 160, True, 0)
bitmap(7, 200, 0, 160, False, 0x404040)
bitmap(8, 200, 160, 160, False, 0x404040)
for i, color in enumerate(COLORS):
    y = 30 * i + 30
    line(color, 0, 0, show=False)
    for target in (6, 7):
        c.get(target).get(5)
        c.op('findpropstrict', 'flash.geom.Matrix').push(1).push(0).push(0).push(1).push(10).push(y)
        c.op('constructprop', 'flash.geom.Matrix', 6).op('callpropvoid', 'draw', 2)
    line(color, 410, y)
    c.get(5).push('layer').op('setproperty', 'blendMode')
    line(color, 610, y)
    c.get(5).push(True).op('setproperty', 'cacheAsBitmap')
    line(color, 810, y)
    c.get(5).op('findpropstrict', 'flash.filters.GlowFilter').push(0).push(1).push(0).push(0).push(0)
    c.op('constructprop', 'flash.filters.GlowFilter', 5).op('newarray', 1).op('setproperty', 'filters')
    for x in (10, 210):
        line(color, x, 160 + y)
        c.get(5).push(0.5).op('setproperty', 'alpha')
m.save(HERE / 'test.swf', w=1000, h=320)

swf = (HERE / 'test.swf').read_bytes()
at = swf.index(struct.pack('<H', 9 << 6 | 3) + b'\xff\xff\xff') + 5
swf = swf[:at] + probe.define_font4(1, 'Exo2', probe.exo) + swf[at:]
(HERE / 'test.swf').write_bytes(swf[:4] + struct.pack('<I', len(swf)) + swf[8:])
