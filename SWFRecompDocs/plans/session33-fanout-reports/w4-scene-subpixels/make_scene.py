"""scene_edges.swf: which targets share the sub-pixels of a pixel at HIGH (s33 w4-scene-subpixels).
python3 make_scene.py BENCH_DIR OUT.swf; BENCH_DIR holds make_bench.py of w1-high-scan-cost-bench.

640 x 480, SWF 8, one still picture. Every cell is a coloured shape over a ground, at a
fraction of a pixel, with a second opaque shape that covers part of the first one's edge.
Row 1  ground: nothing, a gradient, a blurred shape, a shape with cacheAsBitmap,
       a gradient with cacheAsBitmap; row 2: the same grounds, translucent shapes
Row 3, 4  the upper shape in a sprite with blend mode 2 to 14 (ALPHA and ERASE inside
       a LAYER are not here: visual/blend_modes and avm2_layer_group_* have them)
"""
import random, struct, sys
sys.path.insert(0, sys.argv[1])
from make_bench import tag, shape, matrix, swf, Bits

rng = random.Random(41)
t = tag(9, b'\xff\xff\xff')
A, B, G = 1, 3, 5                     # odd numbers: no outline
t += shape(A, rng, 40) + shape(B, rng, 34) + shape(G, rng, 58, gradient=True)
t += tag(39, struct.pack('<HHH', 10 + B, 1, 26 << 6 | 6) + b'\x06' + struct.pack('<HH', 1, B) + b'\0'   # B in a sprite
         + struct.pack('<HH', 1 << 6, 0))

def put(depth, cid, x, y, alpha=256, blend=0, cache=0, blur=0):
    f2 = (2 if blend else 0) | (4 if cache else 0) | (1 if blur else 0)
    d = bytes([0x02 | 0x04 | (0x08 if alpha != 256 else 0), f2]) + struct.pack('<HH', depth, cid) + matrix(round(x * 20), round(y * 20))
    if alpha != 256:
        b = Bits().u(0, 1).u(1, 1).u(10, 4)
        for v in (256, 256, 256, alpha): b.s_(v, 10)
        d += b.bytes()
    if blur: d += b'\x01\x01' + struct.pack('<ii', 6 << 16, 6 << 16) + b'\x08'
    if blend: d += bytes([blend])
    if cache: d += b'\x01'
    return tag(70, d)

n = 1
for row in range(2):
    a = 256 if row == 0 else 140
    for col in range(5):
        x, y = 64 + 126 * col + 0.35, 62 + 120 * row + 0.65
        if col: t += put(n, (0, G, B, B, G)[col], x, y, blur=col == 2, cache=col > 2)
        t += put(n + 1, A, x + 17.3, y + 9.45, a) + put(n + 2, B, x - 14.7, y - 6.2, a)
        n += 3
for i, mode in enumerate(m for m in range(2, 15) if m not in (11, 12)):
    x, y = 58 + 104 * (i % 6) + 0.2, 300 + 118 * (i // 6) + 0.55
    t += put(n, A, x, y) + put(n + 1, 10 + B, x + 21.4, y + 11.7, blend=mode)
    n += 2
t += tag(1, b'') * 2
open(sys.argv[2], 'wb').write(swf(t, 2))
