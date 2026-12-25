#!/usr/bin/env python3
"""renderingMode="cff": the contrast curve by text colour, and lines off the pixel grid.

Regenerate (needs the downloaded mirrors): python3 create_test_swf.py
- Rows 1 to 12: one colour each, at x = 10 on white and at x = 210 on black (a Bitmap).
- Rows 13 to 15: black, y + 0.25, 0.5 and 0.75. Row 16: red by a colorTransform. Row 17: alpha 0.5.
- Rows 18 and 19: scaleX = scaleY = 1.5, and rotation = 10, each a line of its own.
"""
import struct
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'textline_shaping'))
import create_test_swf as probe  # noqa: E402  (textline_shaping's; it writes its own test.swf again)

COLORS = [0x000000, 0x333333, 0x666666, 0x999999, 0xCCCCCC, 0xFFFFFF,
          0xFF0000, 0x00FF00, 0x0000FF, 0xFFFF00, 0x00FFFF, 0xFF00FF]
FTE = 'flash.text.engine.'
m = probe.Movie(version=15)
c = m.iinit
c.get(0).op('getproperty', 'stage').push('low').op('setproperty', 'quality')
c.get(0).op('getproperty', 'stage').push('noScale').op('setproperty', 'scaleMode')
c.op('findpropstrict', 'flash.display.BitmapData').push(200).push(30 * len(COLORS) + 10).push(False).push(0)
c.op('constructprop', 'flash.display.BitmapData', 4).op('coerce_a').set(6)
c.op('findpropstrict', 'flash.display.Bitmap').get(6).op('constructprop', 'flash.display.Bitmap', 1)
c.op('coerce_a').set(9)
c.get(9).push(200).op('setproperty', 'x')
c.get(0).get(9).op('callpropvoid', 'addChild', 1)


def line(color, x, y, **props):
    """A new "ToTaL aeos" at 30 px."""
    c.op('findpropstrict', FTE + 'FontDescription').push('Exo2').push('normal').push('normal').push('embeddedCFF')
    c.op('constructprop', FTE + 'FontDescription', 4).op('coerce_a').set(1)
    c.op('findpropstrict', FTE + 'ElementFormat').get(1).push(30).push(color)
    c.op('constructprop', FTE + 'ElementFormat', 3).op('coerce_a').set(2)
    c.op('findpropstrict', FTE + 'TextElement').push('ToTaL aeos').get(2).op('constructprop', FTE + 'TextElement', 2)
    c.op('coerce_a').set(3)
    c.op('findpropstrict', FTE + 'TextBlock').get(3).op('constructprop', FTE + 'TextBlock', 1).op('coerce_a').set(4)
    c.get(4).push(None).push(10000).op('callproperty', 'createTextLine', 2).op('coerce_a').set(5)
    for name, value in dict(x=x, y=y, **props).items():
        c.get(5).push(value).op('setproperty', name)
    c.get(0).get(5).op('callpropvoid', 'addChild', 1)


for i, color in enumerate(COLORS):
    line(color, 10, 30 * i + 30)
    line(color, 210, 30 * i + 30)
y = 30 * len(COLORS) + 30
for part in (0.25, 0.5, 0.75):
    line(0, 10, y + part)
    y += 30
line(0, 10, y)
c.op('findpropstrict', 'flash.geom.ColorTransform')
for v in (0, 0, 0, 1, 255, 0, 0, 0):
    c.push(v)
c.op('constructprop', 'flash.geom.ColorTransform', 8).op('coerce_a').set(8)
c.get(5).op('getproperty', 'transform').get(8).op('setproperty', 'colorTransform')
line(0, 10, y + 30, alpha=0.5)
line(0, 210, y - 60, scaleX=1.5, scaleY=1.5)
line(0, 210, y, rotation=10)
m.save(HERE / 'test.swf', w=420, h=y + 50)

swf = (HERE / 'test.swf').read_bytes()
at = swf.index(struct.pack('<H', 9 << 6 | 3) + b'\xff\xff\xff') + 5
swf = swf[:at] + probe.define_font4(1, 'Exo2', probe.exo) + swf[at:]
(HERE / 'test.swf').write_bytes(swf[:4] + struct.pack('<I', len(swf)) + swf[8:])
