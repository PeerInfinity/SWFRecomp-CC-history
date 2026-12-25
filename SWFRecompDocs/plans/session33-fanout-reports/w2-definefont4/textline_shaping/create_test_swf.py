#!/usr/bin/env python3
"""Kerning, ligature levels and BitmapData.draw of a TextLine in DefineFont4 faces.

Regenerate (needs the downloaded mirrors): python3 create_test_swf.py
Fonts, all taken from upstream Ruffle tests: "Exo2" is the face of visual/definefont4 as it is (its
GPOS scripts name no language, so strictly no feature applies); "Exo2K" is the same face with a
default language that turns `kern` on; "TestFont" is the face of avm2/textline_metrics (a GPOS
`kern` feature without pairs, and a `kern` table: ab +1000, bc -500, cd +500).
"""
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'ruffle-tests').is_dir())
SWFS = ROOT / 'ruffle-tests/tests/swfs'
sys.path.insert(0, str(SWFS / 'regression/_lib'))
from abcasm import Movie  # noqa: E402
from avm1asm import tag  # noqa: E402


def font_of(path):
    """The first DefineFont4 of a SWF: its OpenType file."""
    raw = (SWFS / path).read_bytes()
    body = zlib.decompress(raw[8:]) if raw[:3] == b'CWS' else raw[8:]
    pos = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
    while True:
        head = struct.unpack_from('<H', body, pos)[0]
        pos += 2
        size = head & 63
        if size == 63:
            size = struct.unpack_from('<I', body, pos)[0]
            pos += 4
        if head >> 6 == 91:
            data = body[pos:pos + size]
            return data[data.index(b'\0', 3) + 1:]
        pos += size


def with_kerning(font):
    """The GPOS table moved to the end of the file, behind it a script list whose `latn` and
    `DFLT` have a default language with feature 0."""
    count = struct.unpack_from('>H', font, 4)[0]
    out = bytearray(font)
    for i in range(count):
        rec = 12 + 16 * i
        if font[rec:rec + 4] == b'GPOS':
            off, size = struct.unpack_from('>II', font, rec + 8)
            table = bytearray(font[off:off + size])
            struct.pack_into('>H', table, 4, len(table))
            lang = struct.pack('>HHHH', 0, 0xFFFF, 1, 0)
            script = struct.pack('>HH', 4, 0) + lang
            table += struct.pack('>H4sH4sH', 2, b'DFLT', 14, b'latn', 14) + script
            while len(out) % 4:
                out += b'\0'
            struct.pack_into('>II', out, rec + 8, len(out), len(table))
            out += table
    return bytes(out)


def define_font4(char_id, name, data):
    return tag(91, struct.pack('<HB', char_id, 4) + name.encode() + b'\0' + data)


exo, plain = font_of('visual/definefont4/test.swf'), font_of('avm2/textline_metrics/test.swf')
FONTS = [('Exo2', exo), ('Exo2K', with_kerning(exo)), ('TestFont', plain)]
TEXT = 'ToTaLT. ffi fi fl ff tt'
CASES = [('Exo2K', TEXT, 'on', 'common'), ('Exo2K', TEXT, 'off', 'common'), ('Exo2K', TEXT, 'auto', 'common'),
         ('Exo2', TEXT, 'on', 'common'), ('Exo2K', TEXT, 'off', 'none'), ('Exo2K', TEXT, 'off', 'minimum'),
         ('Exo2K', TEXT, 'off', 'uncommon'), ('Exo2K', TEXT, 'off', 'exotic'),
         ('TestFont', 'ab', 'on', 'common'), ('TestFont', 'ab', 'off', 'common'), ('TestFont', 'abcd', 'on', 'common')]

m = Movie(version=15)
c = m.iinit
c.get(0).op('getproperty', 'stage').push('low').op('setproperty', 'quality')
c.get(0).op('getproperty', 'stage').push('noScale').op('setproperty', 'scaleMode')
FTE = 'flash.text.engine.'
for i, (font, text, kerning, level) in enumerate(CASES):
    c.op('findpropstrict', FTE + 'FontDescription').push(font).push('normal').push('normal').push('embeddedCFF')
    c.op('constructprop', FTE + 'FontDescription', 4).op('coerce_a').set(1)
    c.op('findpropstrict', FTE + 'ElementFormat').get(1).push(30)
    c.op('constructprop', FTE + 'ElementFormat', 2).op('coerce_a').set(2)
    c.get(2).push(kerning).op('setproperty', 'kerning')
    c.get(2).push(level).op('setproperty', 'ligatureLevel')
    c.op('findpropstrict', FTE + 'TextElement').push(text).get(2).op('constructprop', FTE + 'TextElement', 2)
    c.op('coerce_a').set(3)
    c.op('findpropstrict', FTE + 'TextBlock').get(3).op('constructprop', FTE + 'TextBlock', 1).op('coerce_a').set(4)
    c.get(4).push(None).push(10000).op('callproperty', 'createTextLine', 2).op('coerce_a').set(5)
    c.trace(f'{font} "{text}" kerning={kerning} ligatureLevel={level} width',
            lambda: c.get(5).op('getproperty', 'width'))
    c.get(5).push(10).op('setproperty', 'x')
    c.get(5).push(30 * i + 30).op('setproperty', 'y')
    c.get(0).get(5).op('callpropvoid', 'addChild', 1)
    if i == 0:
        # The first line drawn into a bitmap: as it is, and red under an alpha of 0.5.
        c.op('findpropstrict', 'flash.display.BitmapData').push(400).push(80).push(True).push(0x2000FF00)
        c.op('constructprop', 'flash.display.BitmapData', 4).op('coerce_a').set(6)
        for y, mult in ((30, None), (70, 0.5)):
            c.op('findpropstrict', 'flash.geom.Matrix').push(1).push(0).push(0).push(1).push(10).push(y)
            c.op('constructprop', 'flash.geom.Matrix', 6).op('coerce_a').set(7)
            c.push(None)
            if mult is not None:
                c.op('pop').op('findpropstrict', 'flash.geom.ColorTransform')
                c.push(0).push(0).push(0).push(mult).push(255).push(0).push(0).push(0)
                c.op('constructprop', 'flash.geom.ColorTransform', 8)
            c.op('coerce_a').set(8)
            c.get(6).get(5).get(7).get(8).op('callpropvoid', 'draw', 3)
        c.op('findpropstrict', 'flash.display.Bitmap').get(6).op('constructprop', 'flash.display.Bitmap', 1)
        c.op('coerce_a').set(9)
        c.get(9).push(360).op('setproperty', 'y')
        c.get(0).get(9).op('callpropvoid', 'addChild', 1)
m.save(HERE / 'test.swf', w=400, h=450)

# The fonts go in front of the DoABC tag.
swf = (HERE / 'test.swf').read_bytes()
at = swf.index(struct.pack('<H', 9 << 6 | 3) + b'\xff\xff\xff') + 5
swf = swf[:at] + b''.join(define_font4(i + 1, n, d) for i, (n, d) in enumerate(FONTS)) + swf[at:]
(HERE / 'test.swf').write_bytes(swf[:4] + struct.pack('<I', len(swf)) + swf[8:])
