#!/usr/bin/env python3
"""Probe: static text (DefineText) and placed AVM1 fields at quality LOW.

usage: create_test_swf.py <lowq_avm2_text/test.swf> <out.swf>
(the DefineFont3 is taken from the regression fixture)

Rows 1-3: DefineText, 12 / 24 / 48 px. Rows 4-6: DefineEditText (embedded,
antiAliasType normal), same sizes. Row 7: DefineText 24 px with
CSMTextSettings "advanced". Columns: placed flat at a whole px; flat at
(.4, .6); scaled (1.5, .75); rotated 20 degrees.
"""
import math, struct, sys, zlib

class Bits:
    def __init__(s): s.b = ''
    def u(s, v, n): s.b += format(v & ((1 << n) - 1), '0%db' % n) if n else ''; return s
    def done(s):
        b = s.b + '0' * (-len(s.b) % 8)
        return bytes(int(b[i:i + 8], 2) for i in range(0, len(b), 8))

def nb(*v): return max(1, max((x if x >= 0 else ~x).bit_length() + 1 for x in v))
def rect(x0, x1, y0, y1):
    n = nb(x0, x1, y0, y1); b = Bits().u(n, 5)
    for v in (x0, x1, y0, y1): b.u(v, n)
    return b.done()
def matrix(a, b, c, d, tx, ty):
    f = lambda v: int(round(v * 65536)); o = Bits()
    n = nb(f(a), f(d)); o.u(1, 1).u(n, 5).u(f(a), n).u(f(d), n)
    n = nb(f(b), f(c)); o.u(1, 1).u(n, 5).u(f(b), n).u(f(c), n)
    n = nb(tx, ty); o.u(n, 5).u(tx, n).u(ty, n)
    return o.done()
def tag(c, d): return struct.pack('<HI', c << 6 | 63, len(d)) + d

src = open(sys.argv[1], 'rb').read()
body = zlib.decompress(src[8:]) if src[:3] == b'CWS' else src[8:]
p = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
font = align = None
while p < len(body):
    h, = struct.unpack_from('<H', body, p); p += 2
    c, l = h >> 6, h & 63
    if l == 63: l, = struct.unpack_from('<I', body, p); p += 4
    if c == 75 and font is None: font = body[p:p + l]
    p += l
fid = struct.unpack_from('<H', font)[0]
fl = font[2]; n = font[4]; q = 5 + n
ng, = struct.unpack_from('<H', font, q); q += 2
wide = fl & 8; sz = 4 if wide else 2; fmt = '<I' if wide else '<H'
code_off, = struct.unpack_from(fmt, font, q + ng * sz)
codes = struct.unpack_from('<%dH' % ng, font, q + code_off)
r = q + code_off + 2 * ng
has_layout = bool(fl & 0x80)
adv = struct.unpack_from('<%dH' % ng, font, r + 6) if has_layout else [12000] * ng
print('font', fid, 'glyphs', ''.join(map(chr, codes)), 'layout', has_layout, file=sys.stderr)
text = 'Flash dog'

def define_text(cid, px):
    gi = [codes.index(ord(c)) for c in text]
    ad = [int(round(adv[g] * px * 20 / 20480)) for g in gi]
    gb, ab = max(1, max(gi).bit_length()), nb(*ad)
    d = struct.pack('<H', cid) + rect(0, sum(ad) + 40, 0, px * 30) + b'\0' + bytes([gb, ab])
    d += bytes([0x80 | 8 | 4 | 2 | 1]) + struct.pack('<H', fid) + b'\0\0\0' + struct.pack('<hhH', 40, px * 20 + 13, px * 20)
    d += bytes([len(gi)]); b = Bits()
    for g, a in zip(gi, ad): b.u(g, gb).u(a, ab)
    return tag(11, d + b.done() + b'\0')
def define_edit(cid, px):
    # HasText ReadOnly HasTextColor HasFont | AutoSize NoSelect UseOutlines
    d = struct.pack('<H', cid) + rect(0, 5200, 0, px * 30) + bytes([0x80 | 0x08 | 0x04 | 0x01, 0x40 | 0x10 | 0x01])
    d += struct.pack('<HH', fid, px * 20) + b'\0\0\0\xff' + b'\0' + text.encode() + b'\0'
    return tag(37, d)

W, H = 1180, 640
out = tag(69, struct.pack('<I', 0)) + tag(9, b'\xff\xff\xff') + tag(75, font)
ids = []
for i, px in enumerate((12, 24, 48)): out += define_text(10 + i, px); ids.append(10 + i)
for i, px in enumerate((12, 24, 48)): out += define_edit(20 + i, px); ids.append(20 + i)
out += define_text(30, 24) + tag(74, struct.pack('<HBffB', 30, 1 << 6 | 1 << 3, 0, 0, 0)); ids.append(30)
co, si = math.cos(math.radians(20)), math.sin(math.radians(20))
depth = 1
for r, (cid, y) in enumerate(zip(ids, (10, 60, 130, 260, 310, 380, 540))):
    for c, (a, b, cc, d, dx, dy) in enumerate(((1, 0, 0, 1, 0, 0), (1, 0, 0, 1, 8, 12), (1.5, 0, 0, .75, 0, 0), (co, si, -si, co, 0, 0))):
        out += tag(26, bytes([6]) + struct.pack('<HH', depth, cid) + matrix(a, b, cc, d, (20, 290, 560, 920)[c] * 20 + dx, y * 20 + dy)); depth += 1
out += tag(1, b'') + tag(0, b'')
b = rect(0, W * 20, 0, H * 20) + struct.pack('<HH', 24 << 8, 1) + out
open(sys.argv[2], 'wb').write(b'FWS\x08' + struct.pack('<I', len(b) + 8) + b)
