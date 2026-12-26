"""Movies beyond make_movies.py: a still ground with one mover, and still shapes under foldable colour matrices."""
import os, sys, random, struct
import mkbench as b
mm, sb = b.mm, b.sb
from scan_bench import tag, matrix, swf
def one_moves(top):
    """exact_static_blend_50 with one plain shape that moves, above everything or below the 50 clips"""
    rng = random.Random(34); defs = tag(9, b'\xff\xff\xff'); M = (3, 4, 2)
    for c in range(1, 13): defs += mm.shape(c, rng, rng.randrange(20, 41), 128 if c > 6 else 255)
    for c in range(20): defs += mm.shape(21 + c, rng, rng.randrange(75, 151), 255, False)
    for c in range(6): defs += mm.sprite(51 + c, [mm.place(1, c + 1, matrix(-200, -100)), mm.place(2, c + 7, matrix(240, 160))])
    for c in range(20): defs += mm.place(c + 1, 21 + c, matrix(rng.randrange(2000, 10800), rng.randrange(2000, 7600)))
    t = defs; o = mm.path(rng, 50); mv = (100., 100., 7.3, 4.1, 0.0); d = 200 if top else 25
    for f in range(100):
        if f == 0: t += b''.join(mm.place(30 + i, i % 6 + 51, mm.at(p, 0), M[i % 3]) for i, p in enumerate(o))
        t += mm.place(d, 1 if f == 0 else None, mm.at(mv, f)) + tag(1, b'')
    return swf(t, 100)
def matrices(n):
    rng = random.Random(36); t = tag(9, b'\xff\xff\xff')
    for c in range(1, 13): t += mm.shape(c, rng, rng.randrange(20, 41), 255)
    for i, p in enumerate(mm.path(rng, n)):
        k = [0.0] * 20; k[0], k[6], k[12], k[18] = 0.5, 0.7, 0.9, 1.0
        t += tag(70, bytes([6, 1]) + struct.pack('<HH', i + 1, i % 12 + 1) + mm.at(p, 0) + b'\x01\x06' + struct.pack('<20f', *k))
    return swf(t + tag(1, b'') * 100, 100)
M = dict(exact_blend_grad_50=mm.blended(50, (3, 4, 2), gradient=True), exact_one_moves_above=one_moves(True), exact_one_moves_below=one_moves(False), exact_matrix_12=matrices(12), exact_matrix_50=matrices(50))
for k, d in M.items():
    p = f'{sys.argv[1]}/{k}'; os.makedirs(p, exist_ok=True)
    open(p + '/test.swf', 'wb').write(d); open(p + '/output.txt', 'w').write('')
    open(p + '/test.toml', 'w').write('num_frames = 15\n\n[image_comparisons.output]\ntolerance = 0\nmax_outliers = 0\n')
