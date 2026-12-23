#!/usr/bin/env python3
"""s31 w1-lowq-pixels: how does Flash (HIGH) snap a scrollRect crop?

Patches visual/cache_as_bitmap/scroll_rect_scaled (inner clip placed at 10.45 px, cacheAsBitmap, scrollRect 100 x 100,
under a 2x scale + 12.5 px, so the crop's left / top edge is at device 33.4; FP32 draws it at exactly 33).
  test_a.swf  inner clip at 10.65 (crop edge 33.8), cacheAsBitmap on    34 = round, 33 = floor
  test_b.swf  inner clip at 10.45 (33.4), cacheAsBitmap OFF             whole-px edge = every scrollRect snaps,
                                                                        a grey edge column = only cached ones do
Usage: create_test_swf.py [path/to/scroll_rect_scaled/test.swf]
"""
import pathlib, struct, sys, zlib
HERE = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else \
    HERE.parents[4] / 'ruffle-tests/tests/swfs/visual/cache_as_bitmap/scroll_rect_scaled/test.swf'
d = SRC.read_bytes()
if d[:3] == b'CWS': d = d[:8] + zlib.decompress(d[8:])
head = 8 + (5 + 4 * (d[8] >> 3) + 7) // 8 + 4

def bits(fields):
    s = ''.join(format(v & ((1 << n) - 1), f'0{n}b') for v, n in fields); s += '0' * (-len(s) % 8)
    return bytes(int(s[i:i + 8], 2) for i in range(0, len(s), 8))
def tags(x, p):
    while p < len(x):
        h = struct.unpack_from('<H', x, p)[0]; c, l = h >> 6, h & 63; p += 2
        if l == 63: l = struct.unpack_from('<I', x, p)[0]; p += 4
        yield c, x[p:p + l]; p += l
def tag(c, b): return struct.pack('<HI', c << 6 | 63, len(b)) + b if len(b) > 62 else struct.pack('<H', c << 6 | len(b)) + b
def matrix_len(m):
    b = ''.join(format(q, '08b') for q in m); p = 0
    for _ in range(2):
        p += 1
        if b[p - 1] == '1': p += 5 + 2 * int(b[p:p + 5], 2)
    return (p + 5 + 2 * int(b[p:p + 5], 2) + 7) // 8

def patch(tw, cab):
    def place(b):     # PlaceObject3: flags, flags2, depth, id, MATRIX, [name], [cacheAsBitmap u8]
        rest = b[6 + matrix_len(b[6:]):]
        if not cab: rest = rest[:-1]
        return bytes([b[0], b[1] & ~4 | (4 if cab else 0)]) + b[2:6] + bits([(0, 2), (12, 5), (tw, 12), (tw, 12)]) + rest
    out = b''
    for c, b in tags(d, head):
        if c == 39 and any(k == 70 for k, _ in tags(b, 4)):
            b = b[:4] + b''.join(tag(k, place(q) if k == 70 else q) for k, q in tags(b, 4))
        out += tag(c, b)
    body = d[8:head] + out
    return b'FWS' + d[3:4] + struct.pack('<I', 8 + len(body)) + body

for name, tw, cab in (('test_a', 213, True), ('test_b', 209, False)):
    (HERE / f'{name}.swf').write_bytes(patch(tw, cab)); print(name)
