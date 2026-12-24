#!/usr/bin/env python3
"""Timeline (DefineShape) bitmap fills, minified. usage: timeline_probe.py <out.swf> <swf version> <as3 0|1>
Cells of 100 px, 80 px filled: columns = (fill type 0x40/0x42) x (scale in the fill matrix | in the placement);
rows = scale 0.4; 0.4 at a .45 translation; 0.6; 0.2."""
import struct, sys, zlib
class W:
    def __init__(s): s.b = []
    def u(s, v, n): s.b += [(v >> (n - 1 - i)) & 1 for i in range(n)]
    def s(s, v, n): s.u(v & ((1 << n) - 1), n)
    def out(s):
        b = s.b + [0] * (-len(s.b) % 8); return bytes(sum(b[i + j] << (7 - j) for j in range(8)) for i in range(0, len(b), 8))
def rect(a, b, c, d):
    w = W(); w.u(16, 5); [w.s(v, 16) for v in (a, b, c, d)]; return w.out()
def mat(sx, sy, tx, ty):
    w = W(); w.u(1, 1); w.u(24, 5); w.s(round(sx * 65536), 24); w.s(round(sy * 65536), 24); w.u(0, 1)
    w.u(16, 5); w.s(tx, 16); w.s(ty, 16); return w.out()
def tag(t, x): return struct.pack('<HI', t << 6 | 63, len(x)) + x
def shape(i, ftype, fs, size):
    w = W(); w.u(1, 4); w.u(0, 4)
    w.u(0, 1); w.u(0b00010, 5); w.u(1, 1)                      # style change: fill1 = 1
    for dx, dy in ((size, 0), (0, size), (-size, 0), (0, -size)):
        w.u(1, 1); w.u(1, 1); w.u(13, 4); w.u(1, 1); w.s(dx, 15); w.s(dy, 15)
    w.u(0, 6)
    return tag(2, struct.pack('<H', i) + rect(0, size, 0, size) + bytes([1, ftype]) + struct.pack('<H', 1)
               + mat(20 * fs, 20 * fs, 0, 0) + b'\0' + w.out())
def main(out, ver, as3):
    px = b''.join(bytes([0, (x * 37 + y * 11) & 255, (x * 5 + y * 61) & 255, ((x ^ y) * 29) & 255]) for y in range(64) for x in range(64))
    d = tag(69, struct.pack('<I', 8)) if as3 else b''
    d += tag(9, b'\xff\xff\xff') + tag(20, struct.pack('<HBHH', 1, 5, 64, 64) + zlib.compress(px))
    i = 2
    for r, (sc, off) in enumerate(((.4, 0), (.4, 9), (.6, 0), (.2, 0))):
        for c, (ft, inplace) in enumerate(((0x40, 0), (0x40, 1), (0x42, 0), (0x42, 1))):
            size = round(1600 / sc) if inplace else 1600
            d += shape(i, ft, 1 if inplace else sc, size)
            s = sc if inplace else 1
            d += tag(26, struct.pack('<BHH', 6, i, i) + mat(s, s, (10 + c * 100) * 20 + off, (10 + r * 95) * 20 + off)); i += 1
    d += tag(1, b'') + tag(0, b'')
    b = rect(0, 11000, 0, 8000) + struct.pack('<HH', 12 << 8, 1) + d
    open(out, 'wb').write(b'FWS' + bytes([ver]) + struct.pack('<I', len(b) + 8) + b)
main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
