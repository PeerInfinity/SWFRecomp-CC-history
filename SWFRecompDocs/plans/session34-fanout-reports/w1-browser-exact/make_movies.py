"""Benchmark movies of w1-browser-exact: python3 make_movies.py OUTDIR

640 x 480, 100 frames at 30 a second, SWF 8. Shapes and paths are those of scan_moving_300
(scan_bench.py = session 33's w1-high-scan-cost-bench/make_bench.py), 40 to 80 px.
  exact_translucent_N.swf  N moving shapes of alpha 50 %; every third one turns
  exact_blend_N.swf        N moving clips of two overlapping shapes, one opaque and one of 50 %,
                           with the modes multiply, screen, layer in turn, over 20 still shapes
  exact_blend_grad_50.swf  exact_blend_50 over still shapes with gradients (colours that only the
                           GPU knows)
  exact_cached_N.swf       the clips of exact_blend_N in mode normal with cacheAsBitmap
  exact_static_blend_50.swf  exact_blend_50, but nothing moves
"""
import pathlib, random, struct, sys
import scan_bench as sb
from scan_bench import tag, matrix, swf


def shape(cid, rng, r, alpha, gradient=False):
    """scan_bench.shape as DefineShape3: every colour gets an alpha. Even ids have an outline."""
    t = sb.shape(cid, rng, r, gradient)
    d = t[6:]
    n = (d[2] >> 3) * 4 + 5
    at = 2 + (n + 7) // 8                       # the character id and its box
    head, p = d[:at], at
    assert d[p] == 1; out = d[p:p + 2]
    if gradient:
        q = d.index(b'\x02\x00', p + 2)         # two ramp entries
        out += d[p + 2:q] + b'\x02\x00' + d[q + 2:q + 5] + bytes([alpha]) + b'\xff' + d[q + 6:q + 9] + bytes([alpha]); p = q + 9
    else: out += d[p + 2:p + 5] + bytes([alpha]); p += 5
    if d[p] == 1: out += d[p:p + 6] + bytes([alpha]); p += 6
    else: out += b'\x00'; p += 1
    return tag(32, head + out + d[p:])


def sprite(cid, places):
    return tag(39, struct.pack('<HH', cid, 1) + b''.join(places) + tag(1, b'') + b'\0\0')


def place(depth, cid, m, mode=0, cached=False):
    """PlaceObject3 of a new object, or PlaceObject2 of a move (cid None)."""
    if cid is None: return tag(26, b'\x05' + struct.pack('<H', depth) + m)
    if not mode and not cached: return tag(26, b'\x06' + struct.pack('<HH', depth, cid) + m)
    f2 = (2 if mode else 0) | (4 if cached else 0)
    return tag(70, bytes([6, f2]) + struct.pack('<HH', depth, cid) + m + (bytes([mode]) if mode else b'') + (b'\x01' if cached else b''))


def path(rng, n):
    return [(rng.uniform(40, 600), rng.uniform(40, 440), rng.uniform(-3, 3), rng.uniform(-3, 3),
             rng.uniform(-0.1, 0.1) if i % 3 == 0 else 0.0) for i in range(n)]


def at(o, f):
    x, y, vx, vy, w = o
    return matrix(round((40 + (x + vx * f - 40) % 560) * 20), round((40 + (y + vy * f - 40) % 400) * 20), w * f)


def moving(defs, objs, first, frames=100, still=False):
    """objs: (character, mode, cached, path); depths from `first`."""
    t = defs
    for f in range(frames):
        for i, (cid, mode, cached, o) in enumerate(objs):
            if f == 0: t += place(first + i, cid, at(o, 0), mode, cached)
            elif not still: t += place(first + i, None, at(o, f))
        t += tag(1, b'')
    return swf(t, frames)


def translucent(n):
    rng = random.Random(33)
    defs = tag(9, b'\xff\xff\xff') + b''.join(shape(c, rng, rng.randrange(20, 41), 128) for c in range(1, 13))
    return moving(defs, [(i % 12 + 1, 0, False, o) for i, o in enumerate(path(rng, n))], 1)


def blended(n, modes, cached=False, gradient=False, still=False):
    rng = random.Random(34)
    defs = tag(9, b'\xff\xff\xff')
    for c in range(1, 13): defs += shape(c, rng, rng.randrange(20, 41), 128 if c > 6 else 255)
    for c in range(20): defs += shape(21 + c, rng, rng.randrange(75, 151), 255, gradient)
    for c in range(6): defs += sprite(51 + c, [place(1, c + 1, matrix(-200, -100)), place(2, c + 7, matrix(240, 160))])
    for c in range(20): defs += place(c + 1, 21 + c, matrix(rng.randrange(2000, 10800), rng.randrange(2000, 7600)))
    return moving(defs, [(i % 6 + 51, modes[i % len(modes)], cached, o) for i, o in enumerate(path(rng, n))], 30, still=still)


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    def w(name, data): (out / name).write_bytes(data)
    MODES = (3, 4, 2)   # multiply, screen, layer
    for n in (75, 150, 300, 600): w(f'exact_translucent_{n}.swf', translucent(n))
    for n in (12, 25, 50, 100): w(f'exact_blend_{n}.swf', blended(n, MODES))
    w('exact_blend_grad_50.swf', blended(50, MODES, gradient=True))
    w('exact_static_blend_50.swf', blended(50, MODES, still=True))
    for n in (12, 50): w(f'exact_cached_{n}.swf', blended(n, (0,), cached=True))
    w('scan_moving_300.swf', sb.moving(300)); w('scan_gradient_300.swf', sb.moving(300, gradient=True))
    w('scan_text_20.swf', sb.text()); w('scan_static_20.swf', sb.static())
