#!/usr/bin/env python3
"""DefineFont4 letters with renderingMode="normal" at several sizes, LOW.

Regenerate (needs the downloaded mirrors): python3 create_test_swf.py
- Lines 1 to 8: every letter of the visual/definefont4 face, `normal`, 8 sizes: how a cubic is cut.
- Lines 9 to 11: `cff` at 46, `cff` without hinting at 30, `normal` without hinting at 30: is it the mode or the size.
- Lines 12 and 13 (trace): "TestFontK" is TestFont with ab +800 in its `kern` table; its GPOS lookup
  still holds ab +1000 behind a pair set count of 0. The width at 30 px is 84 with the `kern` table, 90 with GPOS.
"""
import struct
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'textline_shaping'))
import create_test_swf as probe  # noqa: E402  (textline_shaping's; it writes its own test.swf again)


def other_kern(font):
    """TestFont with ab +800 in its `kern` table."""
    out = bytearray(font)
    for i in range(struct.unpack_from('>H', font, 4)[0]):
        rec = 12 + 16 * i
        if font[rec:rec + 4] == b'kern':
            off = struct.unpack_from('>I', font, rec + 8)[0]
            assert struct.unpack_from('>h', font, off + 22)[0] == 1000
            struct.pack_into('>h', out, off + 22, 800)
    return bytes(out)


FONTS = [('Exo2', probe.exo), ('TestFontK', other_kern(probe.plain))]
LETTERS = 'adefghilnostu ADEFGHILNOSTU 4.'
CASES = [('Exo2', LETTERS, s, 'normal', 'horizontalStem') for s in (20, 23, 27, 31, 36, 41, 46, 52)] + [
    ('Exo2', 'ToTaLT adeghnosu', 46, 'cff', 'horizontalStem'), ('Exo2', 'ToTaLT adeghnosu', 30, 'cff', 'none'),
    ('Exo2', 'ToTaLT adeghnosu', 30, 'normal', 'none'),
    ('TestFontK', 'ab', 30, 'normal', 'horizontalStem'), ('TestFontK', 'abcd', 30, 'normal', 'horizontalStem')]

m = probe.Movie(version=15)
c = m.iinit
c.get(0).op('getproperty', 'stage').push('low').op('setproperty', 'quality')
c.get(0).op('getproperty', 'stage').push('noScale').op('setproperty', 'scaleMode')
FTE = 'flash.text.engine.'
y = 0
for font, text, size, mode, hinting in CASES:
    y += size + 8
    c.op('findpropstrict', FTE + 'FontDescription').push(font).push('normal').push('normal').push('embeddedCFF')
    c.push(mode).push(hinting).op('constructprop', FTE + 'FontDescription', 6).op('coerce_a').set(1)
    c.op('findpropstrict', FTE + 'ElementFormat').get(1).push(size)
    c.op('constructprop', FTE + 'ElementFormat', 2).op('coerce_a').set(2)
    c.op('findpropstrict', FTE + 'TextElement').push(text).get(2).op('constructprop', FTE + 'TextElement', 2)
    c.op('coerce_a').set(3)
    c.op('findpropstrict', FTE + 'TextBlock').get(3).op('constructprop', FTE + 'TextBlock', 1).op('coerce_a').set(4)
    c.get(4).push(None).push(10000).op('callproperty', 'createTextLine', 2).op('coerce_a').set(5)
    c.trace(f'{font} "{text}" {size} {mode} {hinting} width', lambda: c.get(5).op('getproperty', 'width'))
    c.get(5).push(10).op('setproperty', 'x')
    c.get(5).push(y).op('setproperty', 'y')
    c.get(0).get(5).op('callpropvoid', 'addChild', 1)
m.save(HERE / 'test.swf', w=900, h=y + 20)

swf = (HERE / 'test.swf').read_bytes()
at = swf.index(struct.pack('<H', 9 << 6 | 3) + b'\xff\xff\xff') + 5
swf = swf[:at] + b''.join(probe.define_font4(i + 1, n, d) for i, (n, d) in enumerate(FONTS)) + swf[at:]
(HERE / 'test.swf').write_bytes(swf[:4] + struct.pack('<I', len(swf)) + swf[8:])
