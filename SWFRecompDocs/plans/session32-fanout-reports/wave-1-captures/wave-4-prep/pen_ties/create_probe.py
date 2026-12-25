#!/usr/bin/env python3
"""Probe: static text at LOW whose pens are exactly on half pixels.

usage: create_probe.py <lowq_avm2_text/test.swf> <out.swf>
Each cell is a DefineText of "Fdg" whose three pens are a WHOLE number of px apart, placed at the matrix below.
Rows: 12, 24, 48 px, then the same again with the advance held in the text record's x offset instead of the matrix.
Columns 0-7: pen x = even+.5, odd+.5, even, odd; each at baseline whole, then baseline .5. Columns 8, 9: x + .45, x + .55.
Bottom: 48 px at x = -0.5, -1.5, -2.5 (one below the other), y whole.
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

def define_text(cid, px, xoff):
    gi = [codes.index(ord(c)) for c in 'Fdg']
    step = -(-max(adv[g] for g in gi) * px // 20480) + 1
    ad = [step * 20] * 3
    gb, ab = max(1, max(gi).bit_length()), nb(*ad)
    d = struct.pack('<H', cid) + rect(0, sum(ad) + 40, -px * 20, px * 10) + b'\0' + bytes([gb, ab])
    d += bytes([0x80 | 8 | 4 | 2 | 1]) + struct.pack('<H', fid) + b'\0\0\0' + struct.pack('<hhH', xoff, 0, px * 20)
    d += bytes([len(gi)]); b = Bits()
    for g, a in zip(gi, ad): b.u(g, gb).u(a, ab)
    return tag(11, d + b.done() + b'\0')
W, H = 1500, 560
out = tag(69, struct.pack('<I', 0)) + tag(9, b'\xff\xff\xff') + tag(75, font)
cid = 10; depth = 1
cols = [(0, 10, 0), (1, 10, 0), (0, 0, 0), (1, 0, 0), (0, 10, 10), (1, 10, 10), (0, 0, 10), (1, 0, 10), (0, 9, 0), (0, 11, 0)]
def put(px, x, y, inrec):
    global out, cid, depth
    out += define_text(cid, px, x % 20 if inrec else 0)
    out += tag(26, bytes([6]) + struct.pack('<HH', depth, cid) + matrix(1, 0, 0, 1, x - x % 20 if inrec else x, y)); cid += 1; depth += 1
for r, (px, y) in enumerate(((12, 30), (24, 80), (48, 150), (12, 230), (24, 280), (48, 350))):
    for c, (odd, fx, fy) in enumerate(cols):
        put(px, (10 + c * 148 + odd) * 20 + fx, y * 20 + fy, r > 2)
for i in range(3): put(48, -10 - 20 * i, (410 + 50 * i) * 20, False)
out += tag(1, b'') + tag(0, b'')
b = rect(0, W * 20, 0, H * 20) + struct.pack('<HH', 24 << 8, 1) + out
open(sys.argv[2], 'wb').write(b'FWS\x08' + struct.pack('<I', len(b) + 8) + b)
