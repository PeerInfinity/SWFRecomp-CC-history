"""Benchmark movies of w1-high-scan-cost: python3 make_bench.py OUTDIR

  scan_moving_N.swf   N shapes of 40 to 80 px that move every frame, a third of
                      them also turning (100 different frames, 640 x 480)
  scan_gradient_300.swf  scan_moving_300 with linear gradients as fills
  scan_text_20.swf    20 lines of 24 embedded letters that move, a third turning
  scan_text_mask.swf  text under a round mask: letters that overlap, two of three
                      lines translucent (a check, not a benchmark)
  scan_static_20.swf  20 shapes of 150 to 300 px that stay (100 frames)
Shapes: 12 kinds, closed outlines of 8 to 12 curves or lines; every second one
has a 2 px outline, every sixth a hole. All colours are opaque.
"""
import math, random, struct, sys, pathlib


class Bits:
    def __init__(s): s.b = []
    def u(s, v, n):
        s.b += [(v >> i) & 1 for i in range(n - 1, -1, -1)]; return s
    def s_(s, v, n): return s.u(v & ((1 << n) - 1), n)
    def bytes(s):
        b = s.b + [0] * (-len(s.b) % 8)
        return bytes(int(''.join(map(str, b[i:i + 8])), 2) for i in range(0, len(b), 8))


def need(*v): return max(max(x, -x - 1).bit_length() for x in v) + 1

def tag(code, d):
    return struct.pack('<HI', code << 6 | 63, len(d)) + d

def rect(x0, x1, y0, y1):
    n = need(x0, x1, y0, y1)
    return Bits().u(n, 5).s_(x0, n).s_(x1, n).s_(y0, n).s_(y1, n).bytes()

def matrix(tx, ty, a=0.0):
    b = Bits()
    if a:
        c, s = round(math.cos(a) * 65536), round(math.sin(a) * 65536)
        n = need(c); b.u(1, 1).u(n, 5).s_(c, n).s_(c, n)
        n = need(s, -s); b.u(1, 1).u(n, 5).s_(s, n).s_(-s, n)
    else: b.u(0, 2)
    n = need(tx, ty)
    return b.u(n, 5).s_(tx, n).s_(ty, n).bytes()

def ring(b, rng, r, k, curved, rev=False):
    pts = []
    for i in range(k):
        q = r * rng.uniform(0.75, 1.0); t = 2 * math.pi * i / k
        pts.append((round(q * math.cos(t)), round(q * math.sin(t))))
    if rev: pts.reverse()
    x, y = pts[0]
    b.u(0, 1).u(1, 5); n = need(x, y); b.u(n, 5).s_(x, n).s_(y, n)
    return pts

def edges(b, pts, r, curved):
    n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        if curved:
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            cx, cy = round(mx * 1.18), round(my * 1.18)
            v = (cx - x0, cy - y0, x1 - cx, y1 - cy); m = max(need(*v), 2)
            b.u(2, 2).u(m - 2, 4)
            for q in v: b.s_(q, m)
        else:
            v = (x1 - x0, y1 - y0); m = max(need(*v), 2)
            b.u(3, 2).u(m - 2, 4).u(1, 1)
            for q in v: b.s_(q, m)

def shape(cid, rng, r_px, gradient=False):
    r = r_px * 20; stroke = cid % 2 == 0; curved = cid % 3 != 0
    col = bytes(rng.randrange(256) for _ in range(3))
    d = struct.pack('<H', cid) + rect(-r - r // 4, r + r // 4, -r - r // 4, r + r // 4)
    if gradient:   # the ramp spans the shape: 32768 units of the square = 2 r
        n = need(r * 4); g = Bits().u(1, 1).u(n, 5).s_(r * 4, n).s_(r * 4, n).u(0, 1).u(1, 5).s_(0, 1).s_(0, 1).bytes()
        d += b'\x01\x10' + g + b'\x02\x00' + col + b'\xff' + bytes(255 - c for c in col)
    else: d += b'\x01\x00' + col
    d += b'\x01' + struct.pack('<H', 40) + b'\x20\x20\x20' if stroke else b'\x00'
    b = Bits().u(1, 4).u(1 if stroke else 0, 4)
    for hole in range(2 if cid % 6 == 1 else 1):
        rr = r // 3 if hole else r
        # StyleChange: move to, and on the first contour also the styles
        k = rng.randrange(8, 13); pts = []
        for i in range(k):
            q = rr * rng.uniform(0.75, 1.0); t = 2 * math.pi * i / k
            pts.append((round(q * math.cos(t)), round(q * math.sin(t))))
        if hole: pts.reverse()
        x, y = pts[0]; n = need(x, y)
        flags = 1 | (0 if hole else (4 | (8 if stroke else 0)))   # moveTo, fill1, line
        b.u(0, 1).u(flags, 5).u(n, 5).s_(x, n).s_(y, n)
        if not hole:
            b.u(1, 1)
            if stroke: b.u(1, 1)
        edges(b, pts, rr, curved)
    b.u(0, 6)
    return tag(2, d + b.bytes())

def font(fid, rng):
    """DefineFont2: 12 made-up letters of straight and curved edges, 1024 units an em."""
    glyphs = []
    for c in range(12):
        b = Bits().u(1, 4).u(0, 4)
        for hole in range(1 + (c % 3 == 0)):
            rr = 130 if hole else 330; k = rng.randrange(7, 11)
            pts = []
            for i in range(k):
                q = rr * rng.uniform(0.75, 1.0); a = 2 * math.pi * i / k
                pts.append((round(300 + q * math.cos(a)), round(-350 + q * math.sin(a))))
            if hole: pts.reverse()
            x, y = pts[0]; n = need(x, y)
            b.u(0, 1).u(1 | (0 if hole else 2), 5).u(n, 5).s_(x, n).s_(y, n)
            if not hole: b.u(1, 1)
            edges(b, pts, rr, False) if c % 2 else edges_font(b, pts)
        b.u(0, 6); glyphs.append(b.bytes())
    d = struct.pack('<HBB', fid, 0x04, 0) + b'\x01F' + struct.pack('<H', 12)   # wide codes
    at = 2 * 13; off = []
    for g in glyphs: off.append(at); at += len(g)
    d += b''.join(struct.pack('<H', o) for o in off + [at]) + b''.join(glyphs)
    return tag(48, d + b''.join(struct.pack('<H', 65 + c) for c in range(12)))

def edges_font(b, pts):
    n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        cx, cy = round((x0 + x1) / 2 + (y1 - y0) / 6), round((y0 + y1) / 2 - (x1 - x0) / 6)
        v = (cx - x0, cy - y0, x1 - cx, y1 - cy); m = max(need(*v), 2)
        b.u(2, 2).u(m - 2, 4)
        for q in v: b.s_(q, m)

def line(cid, fid, rng, size, step, letters, alpha=255):
    """DefineText2: one record; step = the advance in 1/100 em."""
    adv = round(size * 20 * step / 100)
    b = bytes([8, 12])   # bits of a letter, of an advance
    r = b'\x8c' + struct.pack('<H', fid) + bytes(rng.randrange(160) for _ in range(3)) + bytes([alpha]) + struct.pack('<H', size * 20)
    g = Bits()
    for _ in range(letters): g.u(rng.randrange(12), 8).s_(adv, 12)
    w = adv * letters + size * 20
    return tag(33, struct.pack('<H', cid) + rect(0, w, -size * 20, size * 10) + matrix(0, 0) + b + r + bytes([letters]) + g.bytes() + b'\0')

def text(frames=100, n=20):
    rng = random.Random(35)
    t = tag(9, b'\xff\xff\xff') + font(1, rng) + b''.join(line(c + 2, 1, rng, 12 + c, 62, 24) for c in range(n))
    obj = [(rng.uniform(10, 300), rng.uniform(40, 440), rng.uniform(-1, 1), rng.uniform(-1, 1),
            rng.uniform(-0.02, 0.02) if i % 3 == 0 else 0.0) for i in range(n)]
    for f in range(frames):
        for i, (x, y, vx, vy, w) in enumerate(obj):
            m = matrix(round((x + vx * f) * 20), round((y + vy * f) * 20), w * f)
            t += tag(26, (b'\x06' + struct.pack('<HH', i + 1, i + 2) if f == 0 else b'\x05' + struct.pack('<H', i + 1)) + m)
        t += tag(1, b'')
    return swf(t, frames)

def masked():
    rng = random.Random(36)
    t = tag(9, b'\xe0\xf0\xff') + font(1, rng) + shape(50, rng, 150)
    t += b''.join(line(c + 2, 1, rng, 20 + 6 * c, 38, 40, (255, 128, 90)[c % 3]) for c in range(9))
    t += tag(26, b'\x46' + struct.pack('<HH', 1, 50) + matrix(5003, 4807) + struct.pack('<H', 6))
    for c in range(9):   # lines 1 to 5 under the mask, the rest beside it
        m = matrix(1601 + 131 * c, 2203 + 1003 * c, 0.03 * (c % 3))
        t += tag(26, b'\x06' + struct.pack('<HH', c + 2, c + 2) + m)
    return swf(t + tag(1, b'') * 2, 2)

def swf(tags, frames, w=640, h=480):
    body = rect(0, w * 20, 0, h * 20) + struct.pack('<HH', 30 << 8, frames) + tags + struct.pack('<H', 0)
    return b'FWS\x08' + struct.pack('<I', 8 + len(body)) + body

def moving(n, frames=100, gradient=False):
    rng = random.Random(33)
    t = tag(9, b'\xff\xff\xff') + b''.join(shape(c, rng, rng.randrange(20, 41), gradient) for c in range(1, 13))
    obj = [(rng.uniform(40, 600), rng.uniform(40, 440), rng.uniform(-3, 3), rng.uniform(-3, 3),
            rng.uniform(-0.1, 0.1) if i % 3 == 0 else 0.0) for i in range(n)]
    for f in range(frames):
        for i, (x, y, vx, vy, w) in enumerate(obj):
            px, py = 40 + (x + vx * f - 40) % 560, 40 + (y + vy * f - 40) % 400
            m = matrix(round(px * 20), round(py * 20), w * f)
            if f == 0: t += tag(26, b'\x06' + struct.pack('<HH', i + 1, i % 12 + 1) + m)
            else: t += tag(26, b'\x05' + struct.pack('<H', i + 1) + m)
        t += tag(1, b'')
    return swf(t, frames)

def static(frames=100):
    rng = random.Random(34)
    t = tag(9, b'\xff\xff\xff') + b''.join(shape(c, rng, rng.randrange(75, 151)) for c in range(1, 21))
    for c in range(1, 21):
        t += tag(26, b'\x06' + struct.pack('<HH', c, c) + matrix(rng.randrange(2000, 10800), rng.randrange(2000, 7600)))
    return swf(t + tag(1, b'') * frames, frames)

if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for n in (75, 150, 300, 600): (out / f'scan_moving_{n}.swf').write_bytes(moving(n))
    (out / 'scan_gradient_300.swf').write_bytes(moving(300, gradient=True))
    (out / 'scan_text_20.swf').write_bytes(text())
    (out / 'scan_text_mask.swf').write_bytes(masked())
    (out / 'scan_static_20.swf').write_bytes(static())
