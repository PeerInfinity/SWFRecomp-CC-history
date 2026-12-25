#!/usr/bin/env python3
"""Writes the four capture probes of s33 w1-pixel-tail next to this file.

avm1_twip_round, avm2_twip_round: the same 96 cells, once without and once with
ActionScript 3. Each cell is a sprite at a whole px, scaled by S, with one black
rect in it whose place is S * tx twips. The cell's list of fractions is around x.5
px; the last bit tells whether Flash rounds the composed place to whole twips first
(x.4977 -> x.50 -> the even px) or not (x.4977 -> x). Rows 0-7 vary x, rows 8-15 y.

avm1_cached_disc_low: discs of radius 50 px, column 1 plain, column 2 with
cacheAsBitmap on the root sprite, column 3 on the shape in it, with and without an
opaqueBackground. Shows which of them Flash draws in 16 strips at LOW.

scaled_strokes_low: rectangles with a 20 px outline under eight scales (columns),
plain, with cacheAsBitmap and with a BlurFilter of 2 (rows). Capture it in a window of
640x240, 960x360 and 1280x480: which of these make Flash's outline narrower than
the scale says.
"""
import importlib.util, pathlib, struct
HERE = pathlib.Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "ruffle-tests").is_dir())
spec = importlib.util.spec_from_file_location("b", ROOT / "ruffle-tests/tests/swfs/regression/avm2_layer_group_overlap_alpha/create_test_swf.py")
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
SCALES = [0.55545, 0.8003, 1.3307, 0.31113, 0.55545, 0.8003, 1.3307, 0.31113]
WANT = [0.476, 0.482, 0.488, 0.494, 0.4977, 0.506]

def matrix(tx, ty, s=None):
    w = b.BW()
    if s is None: w.u(0, 1)
    else:
        w.u(1, 1); w.u(20, 5); w.sb(round(s * 65536), 20); w.sb(round(s * 65536), 20)
    w.u(0, 1); w.u(18, 5); w.sb(tx, 18); w.sb(ty, 18)
    return w.bytes()

def place(depth, cid, tx, ty, s=None):
    return b.tag(26, bytes([0x06]) + struct.pack("<HH", depth, cid) + matrix(tx, ty, s))

def place3(depth, cid, tx, ty, cab, bg):
    f1 = 0x06; f2 = (0x04 if cab else 0) | (0x40 if bg else 0)
    return b.tag(70, bytes([f1, f2]) + struct.pack("<HH", depth, cid) + matrix(tx, ty)
                 + (b"\1" if cab else b"") + (bytes(bg) if bg else b""))

def movie(tags, w, h, as3):
    t = [b.tag(69, bytes([8 if as3 else 0, 0, 0, 0])), b.tag(9, b"\xff\xff\xff")]
    if as3:
        abc = (struct.pack("<HH", 16, 46) + bytes(7) + bytes([1, 0, 0, 0, 0]) + bytes([0, 0, 1, 0, 0])
               + bytes([1, 0, 1, 1, 0, 1, 3, 0xD0, 0x30, 0x47, 0, 0]))
        t.append(b.tag(82, struct.pack("<I", 1) + b"\0" + abc))
    body = b.rect(0, w * 20, 0, h * 20, 16) + struct.pack("<BBH", 0, 24, 1) + b"".join(t + tags + [b.tag(1, b""), b.tag(0, b"")])
    return b"FWS" + bytes([11]) + struct.pack("<I", 8 + len(body)) + body

def cells():
    """(column, row, scale, child twips, exact px)"""
    out = []
    for r in range(16):
        s = round(SCALES[r % 8] * 65536) / 65536
        for c, want in enumerate(WANT):
            base = 100 + 300 * (r % 8 >= 4)
            t = min(range(base, base + 4000), key=lambda t: (abs((s * t / 20) % 1 - want), t))
            out.append((c, r, s, t, s * t / 20))
    return out

def twip(as3):
    tags = [b.shape3(1, 0, 0, 20, 20, (0, 0, 0, 255))]
    X = 400
    for i, (c, r, s, t, px) in enumerate(cells()):
        xd = r < 8
        off = int(px) // 2 * 2      # keeps the parity of the px
        tags.append(b.sprite(10 + i, [place(1, 1, t if xd else 0, 0 if xd else t)]))
        x0, y0 = 10 + 40 * c + (0 if xd else 260), 10 + 40 * (r % 8)
        tags.append(place(1 + i, 10 + i, (x0 - (off if xd else 0)) * 20, (y0 - (0 if xd else off)) * 20, s))
    return movie(tags, 520, 340, as3)

def disc(sid, r):
    import math
    R = r * 20; n = 8; q = math.pi / n
    pts = []
    for k in range(n):
        a = 2 * q * k; m = a + q; e = a + 2 * q
        pts.append((R + R / math.cos(q) * math.cos(m), R + R / math.cos(q) * math.sin(m), R + R * math.cos(e), R + R * math.sin(e)))
    w = b.BW(); w.u(1, 4); w.u(0, 4)
    x, y = 2 * R, R
    for f in (0, 0, 0, 0, 1, 1): w.u(f, 1)
    w.u(15, 5); w.sb(x, 15); w.sb(y, 15); w.u(1, 1)
    for cx, cy, ax, ay in pts:
        cx, cy, ax, ay = map(round, (cx, cy, ax, ay))
        w.u(1, 1); w.u(0, 1); w.u(13, 4)
        for v in (cx - x, cy - y, ax - cx, ay - cy): w.sb(v, 15)
        x, y = ax, ay
    w.u(0, 6)
    return b.tag(32, struct.pack("<H", sid) + b.rect(0, 2 * R, 0, 2 * R) + bytes([1, 0, 0, 0, 255, 255, 0]) + w.bytes())

def cached():
    tags = [disc(1, 50)]; d = 1
    for row, bg in enumerate((None, (0, 255, 0, 255))):
        for col in range(3):
            sid = 10 + d
            tags.append(b.sprite(sid, [place3(1, 1, 0, 0, col == 2, bg if col == 2 else None)]))
            tags.append(place3(d, sid, (10 + 120 * col) * 20 + 10, (10 + 120 * row) * 20 + 10, col == 1, bg if col < 2 else None))
            d += 1
    return movie(tags, 380, 250, False)

STROKE_SCALES = [(0.4117, 0.5557), (0.5557, 0.4117), (0.489, 0.489), (0.5, 0.5), (0.7, 0.3), (0.3, 0.7), (0.9, 0.5), (0.35, 0.35)]

def outline(sid, size, width):
    """DefineShape3: a black outline, width px wide, round a size x size px square."""
    n, h = size * 20, width * 10
    w = b.BW(); w.u(0, 4); w.u(1, 4)
    for f in (0, 0, 1, 0, 0, 1): w.u(f, 1)      # line style and moveTo
    w.u(15, 5); w.sb(0, 15); w.sb(0, 15); w.u(1, 1)
    for vertical, d in ((0, n), (1, n), (0, -n), (1, -n)):
        w.u(1, 1); w.u(1, 1); w.u(13, 4); w.u(0, 1); w.u(vertical, 1); w.sb(d, 15)
    w.u(0, 6)
    return b.tag(32, struct.pack("<H", sid) + b.rect(-h, n + h, -h, n + h) + bytes([0, 1])
                 + struct.pack("<H", width * 20) + bytes([0, 0, 0, 255]) + w.bytes())

def strokes():
    tags = [outline(1, 60, 20)]; d = 1
    for row in range(3):
        for col, (sx, sy) in enumerate(STROKE_SCALES):
            w = b.BW(); w.u(1, 1); w.u(20, 5); w.sb(round(sx * 65536), 20); w.sb(round(sy * 65536), 20)
            w.u(0, 1); w.u(18, 5); w.sb((14 + 80 * col) * 20, 18); w.sb((14 + 80 * row) * 20, 18)
            f2 = (0, 0x04, 0x01)[row]
            extra = (b"", b"\1", bytes([1, 1]) + struct.pack("<II", 2 << 16, 2 << 16) + bytes([1 << 3]))[row]
            tags.append(b.sprite(10 + d, [b.place2(1, 1)]))
            tags.append(b.tag(70, bytes([0x06, f2]) + struct.pack("<HH", d, 10 + d) + w.bytes() + extra))
            d += 1
    return movie(tags, 640, 240, False)

if __name__ == "__main__":
    for name, data in (("avm1_twip_round", twip(False)), ("avm2_twip_round", twip(True)), ("avm1_cached_disc_low", cached()), ("scaled_strokes_low", strokes())):
        (HERE / name).mkdir(exist_ok=True)
        (HERE / name / "test.swf").write_bytes(data)
        (HERE / name / "output.txt").write_text("")
        (HERE / name / "test.toml").write_text('num_ticks = 1\n\n[image_comparisons.output]\ntolerance = 0\n\n[player_options]\nwith_renderer = { optional = false, quality = "low" }\n')
