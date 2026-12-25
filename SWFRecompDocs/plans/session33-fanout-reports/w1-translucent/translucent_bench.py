#!/usr/bin/env python3
# translucent_bench.py OUT N FRAMES: N squares of 60 px at alpha 0.5, each over the ones before, SWF 8, 550 x 400.
import struct, sys
out, n, frames = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
class Bits:
    def __init__(s): s.b = ''
    def u(s, v, k): s.b += format(v & ((1 << k) - 1), '0%db' % k) if k else ''; return s
    def done(s): s.b += '0' * (-len(s.b) % 8); return bytes(int(s.b[i:i+8], 2) for i in range(0, len(s.b), 8))
def rect(x0, x1, y0, y1): return Bits().u(16, 5).u(x0, 16).u(x1, 16).u(y0, 16).u(y1, 16).done()
def tag(c, d): return struct.pack('<HI', c << 6 | 63, len(d)) + d
def shape(i, rgba):
    b = Bits().u(1, 4).u(0, 4)
    b.u(0, 1).u(0b00101, 5).u(1, 5).u(0, 1).u(0, 1).u(1, 1)       # move to (0, 0), fill1 = 1
    for h, v in ((1200, 0), (0, 1200), (-1200, 0), (0, -1200)): b.u(3, 2).u(13, 4).u(1, 1).u(h, 15).u(v, 15)
    b.u(0, 6)
    return tag(32, struct.pack('<H', i) + rect(0, 1200, 0, 1200) + b'\x01\x00' + bytes(rgba) + b'\x00' + b.done())
body = tag(9, bytes((255, 255, 255)))
for k in range(4): body += shape(k + 1, ((40, 90, 200, 128), (200, 60, 30, 128), (30, 180, 80, 128), (120, 20, 140, 128))[k])
for d in range(n):
    m = Bits().u(0, 1).u(0, 1).u(15, 5).u(20 * (d * 7 % 480), 15).u(20 * (d * 11 % 330), 15).done()
    body += tag(26, bytes((6,)) + struct.pack('<HH', d + 1, d % 4 + 1) + m)
body += b'\x40\x00' * frames + b'\x00\x00'
head = rect(0, 11000, 0, 8000) + struct.pack('<HH', 0x1E00, frames)
open(out, 'wb').write(b'FWS\x08' + struct.pack('<I', 8 + len(head) + len(body)) + head + body)
