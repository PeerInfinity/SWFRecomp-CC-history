#!/usr/bin/env python3
"""renderingMode="cff" on a surface with an alpha: at which luminance the contrast curve changes.

Regenerate (needs the downloaded mirrors): python3 create_test_swf.py
Cells of 60 x 30 px, 16 in a row, each "oT" at 30 px with cacheAsBitmap = true:
rows 1 to 4: the greys 0, 4, 8 ... 252; row 5: red 15, 31 ... 255; row 6: green; row 7: blue.
Rows 8 to 14: the same on a black Bitmap.
"""
import struct
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'textline_shaping'))
import create_test_swf as probe  # noqa: E402  (textline_shaping's; it writes its own test.swf again)

COLORS = [g * 0x010101 for g in range(0, 256, 4)] + [(16 * i + 15) << k for k in (16, 8, 0) for i in range(16)]
FTE = 'flash.text.engine.'
m = probe.Movie(version=15)
c = m.iinit
c.get(0).op('getproperty', 'stage').push('low').op('setproperty', 'quality')
c.get(0).op('getproperty', 'stage').push('noScale').op('setproperty', 'scaleMode')


def bitmap(local, x, y, h, transparent, fill):
    """A new 960 x h bitmap in `local`, on the stage."""
    c.op('findpropstrict', 'flash.display.BitmapData').push(960).push(h).push(transparent).push(fill)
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
    c.op('findpropstrict', FTE + 'TextElement').push('oT').get(2).op('constructprop', FTE + 'TextElement', 2)
    c.op('coerce_a').set(3)
    c.op('findpropstrict', FTE + 'TextBlock').get(3).op('constructprop', FTE + 'TextBlock', 1).op('coerce_a').set(4)
    c.get(4).push(None).push(10000).op('callproperty', 'createTextLine', 2).op('coerce_a').set(5)
    c.get(5).push(x).op('setproperty', 'x')
    c.get(5).push(y).op('setproperty', 'y')
    if show:
        c.get(0).get(5).op('callpropvoid', 'addChild', 1)


bitmap(6, 0, 210, 210, False, 0)
for top in (0, 210):
    for i, color in enumerate(COLORS):
        line(color, 60 * (i % 16) + 10, top + 30 * (i // 16) + 27)
        c.get(5).push(True).op('setproperty', 'cacheAsBitmap')
m.save(HERE / 'test.swf', w=960, h=420)

swf = (HERE / 'test.swf').read_bytes()
at = swf.index(struct.pack('<H', 9 << 6 | 3) + b'\xff\xff\xff') + 5
swf = swf[:at] + probe.define_font4(1, 'Exo2', probe.exo) + swf[at:]
(HERE / 'test.swf').write_bytes(swf[:4] + struct.pack('<I', len(swf)) + swf[8:])
