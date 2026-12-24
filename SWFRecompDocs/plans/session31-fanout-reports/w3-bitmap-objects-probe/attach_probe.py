#!/usr/bin/env python3
"""AVM1 attachBitmap probe, SWF 8. usage: attach_probe.py <out.swf>
A 64 x 64 bitmap (linkage "b") is attached to 24 clips made with createEmptyMovieClip; 550 x 400 stage.
Rows 1, 2: smoothing true, false (4th argument): scales 100, 75, 50, 40, 20, 75 at .4 / .45 px, 40 at .4 / .45 px, 110.
Row 3: 150 % smoothed, 150 % unsmoothed, 300 % smoothed, 200 % unsmoothed.
Below: rotated 30 degrees, 100 % smoothed / unsmoothed, 40 % smoothed / unsmoothed. Traces "done"."""
import struct, sys, zlib
class W:
    def __init__(s): s.b = []
    def u(s, v, n): s.b += [(v >> (n - 1 - i)) & 1 for i in range(n)]
    def out(s):
        b = s.b + [0] * (-len(s.b) % 8); return bytes(sum(b[i + j] << (7 - j) for j in range(8)) for i in range(0, len(b), 8))
def rect(a, b, c, d):
    w = W(); w.u(16, 5); [w.u(v & 0xffff, 16) for v in (a, b, c, d)]; return w.out()
def tag(t, x): return struct.pack('<HI', t << 6 | 63, len(x)) + x
def push(*v):
    o = b''
    for x in v:
        if isinstance(x, str): o += b'\0' + x.encode() + b'\0'
        elif isinstance(x, bool): o += b'\5' + bytes([x])
        elif isinstance(x, int): o += b'\7' + struct.pack('<i', x)
        else:
            d = struct.pack('<d', x); o += b'\6' + d[4:] + d[:4]
    return b'\x96' + struct.pack('<H', len(o)) + o
GET, SET, MEMBER, SETM, CALLM, POP, TRACE = b'\x1c', b'\x1d', b'\x4e', b'\x4f', b'\x52', b'\x17', b'\x26'
def code():
    # bd = flash.display.BitmapData.loadBitmap("b")
    c = push('bd', 'b', 1, 'flash') + GET + push('display') + MEMBER + push('BitmapData') + MEMBER + push('loadBitmap') + CALLM + SET
    cells = []
    for r, sm in enumerate((True, False)):
        for i, (s, f) in enumerate(((100, 0), (75, 0), (50, 0), (40, 0), (20, 0), (75, 1), (40, 1), (110, 0))):
            cells.append((10 + i * 66 + .4 * f, 10 + r * 80 + .45 * f, s, 0, sm))
    cells += [(10, 170, 150, 0, True), (114, 170, 150, 0, False), (218, 170, 300, 0, True), (418, 170, 200, 0, False)]
    cells += [(60, 280, 100, 30, True), (160, 280, 100, 30, False), (230, 364, 40, 30, True), (290, 364, 40, 30, False)]
    for n, (x, y, s, rot, sm) in enumerate(cells):
        name = 'c%d' % n
        c += push(n + 1, name, 2, '_root') + GET + push('createEmptyMovieClip') + CALLM + POP
        c += push(sm, 'auto', 1) + push('bd') + GET + push(4, '_root') + GET + push(name) + MEMBER + push('attachBitmap') + CALLM + POP
        for p, v in (('_x', x), ('_y', y), ('_xscale', s), ('_yscale', s), ('_rotation', rot)):
            c += push('_root') + GET + push(name) + MEMBER + push(p, float(v)) + SETM
    return c + push('done') + TRACE + b'\0', cells
def main(out):
    px = b''.join(bytes([0, (x * 37 + y * 11) & 255, (x * 5 ^ y * 91) & 255, (x * y * 7) & 255]) for y in range(64) for x in range(64))
    c, cells = code()
    d = tag(9, b'\xff\xff\xff') + tag(20, struct.pack('<HBHH', 1, 5, 64, 64) + zlib.compress(px, 9))
    d += tag(56, struct.pack('<HH', 1, 1) + b'b\0') + tag(12, c) + tag(1, b'') + tag(0, b'')
    b = rect(0, 11000, 0, 8000) + struct.pack('<HH', 12 << 8, 1) + d
    open(out, 'wb').write(b'FWS' + bytes([8]) + struct.pack('<I', len(b) + 8) + b)
    for n, q in enumerate(cells): print(n, *q)
main(sys.argv[1])
