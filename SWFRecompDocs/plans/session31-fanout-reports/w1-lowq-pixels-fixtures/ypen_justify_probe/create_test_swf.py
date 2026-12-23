#!/usr/bin/env python3
"""s31 w1-lowq-pixels: does Flash LOW round a JUSTIFIED field's baseline in world space?

FP32 LOW text/style_changes_in_html: field 5 (align = justify, y 68.5) draws its baseline at 98 = round(68.5 + 29.16);
every other measured field at an even + .5 y keeps the field-local rule (68 + 29). Field 5's DefineEditText record
differs from fields 6 / 7 only in `align` (3 vs 0); the s30 probe (ypen_scope_probe, all left-aligned, SWF 8) also did
not vary the SWF version (the corpus SWF is 15), so this ships as v8 and v15.

Font 1 = that SWF's DefineFont3 + DefineFontAlignZones, 30 px. Every field: x 10.25, y EVEN + .5, 440 x 40 px (r6: 80).
  r0  left, HTML                                   (control: local)
  r1  tag align 3 + <p align="justify">            (= field 5)
  r2  tag align 3, plain text
  r3  tag align 0 + <p align="justify">
  r4  tag align 2 (center), plain
  r5  tag align 1 (right), plain
  r6  tag align 3, plain, word-wrapped onto two lines (a line that really is justified)
Local rule: baseline = y0 - .5 + 29; world rule: 1 px lower.
Usage: create_test_swf.py [path/to/style_changes_in_html/test.swf]
"""
import pathlib, struct, sys, zlib
HERE = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else \
    HERE.parents[4] / 'ruffle-tests/tests/swfs/text/style_changes_in_html/test.swf'

def raw_tags(path):
    d = path.read_bytes()
    if d[:3] == b'CWS': d = d[:8] + zlib.decompress(d[8:])
    p = 8 + (5 + 4 * (d[8] >> 3) + 7) // 8 + 4
    while p < len(d):
        h = struct.unpack_from('<H', d, p)[0]; c, l = h >> 6, h & 63; p += 2
        if l == 63: l = struct.unpack_from('<I', d, p)[0]; p += 4
        yield c, d[p:p + l]; p += l

def tag(c, b): return struct.pack('<HI', c << 6 | 63, len(b)) + b
def bits(fields):
    s = ''.join(format(v & ((1 << n) - 1), f'0{n}b') for v, n in fields if n); s += '0' * (-len(s) % 8)
    return bytes(int(s[i:i + 8], 2) for i in range(0, len(s), 8))
def rect(x0, x1, y0, y1): return bits([(17, 5)] + [(v, 17) for v in (x0, x1, y0, y1)])
def place(d, cid, x, y): return tag(26, bytes([6]) + struct.pack('<HH', d, cid) + bits([(0, 2), (16, 5), (round(x * 20), 16), (round(y * 20), 16)]))
def edit(cid, h, align, html, text):
    # HasText WordWrap Multiline ReadOnly HasTextColor HasFont / HasLayout NoSelect [HTML] UseOutlines
    return tag(37, struct.pack('<H', cid) + rect(0, 440 * 20, 0, h * 20) + bytes([0xED, 0x33 if html else 0x31])
               + struct.pack('<HH', 1, 600) + bytes([0, 0, 0, 255]) + struct.pack('<BHHHh', align, 0, 0, 0, 0) + b'\0' + text + b'\0')

T = b'Regular and Regular'
ROWS = [(0, True, b'<p align="left">' + T + b'</p>'), (3, True, b'<p align="justify">' + T + b'</p>'), (3, False, T),
        (0, True, b'<p align="justify">' + T + b'</p>'), (2, False, T), (1, False, T), (3, False, b' '.join([T] * 2))]

def build(version):
    src = list(raw_tags(SRC))
    font = [next(b for c, b in src if c == k and b[:2] == b'\1\0') for k in (75, 73)]
    push = b'\0_quality\0' + b'\0LOW\0'
    act = b'\x96' + struct.pack('<H', len(push)) + push + b'\x1d\0'
    tags = tag(69, bytes(4)) + tag(9, b'\xff\xff\xff') + tag(12, act) + tag(75, font[0]) + tag(73, font[1])
    for i, (align, html, text) in enumerate(ROWS):
        tags += edit(10 + i, 80 if i == 6 else 40, align, html, text) + place(1 + i, 10 + i, 10.25, 4.5 + 40 * i)
    tags += struct.pack('<HH', 1 << 6, 0)
    body = rect(0, 480 * 20, 0, 340 * 20) + struct.pack('<HH', 30 << 8, 1) + tags
    out = HERE / f'test_v{version}.swf'
    out.write_bytes(b'FWS' + bytes([version]) + struct.pack('<I', 8 + len(body)) + body); print(out.name, out.stat().st_size)

for v in (8, 15): build(v)
