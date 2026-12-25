#!/usr/bin/env python3
"""Probes of `w3-scaled-window` (Flash Player 32 requests). Run it: writes <name>/test.swf beside it.

strokes_avm2: scaled_strokes_low of w1-pixel-tail as an AVM2 movie (same tags, no script). One
picture per window: does AVM2 cut an outline at the bitmap's edge as AVM1 does?
box_edges / box_edges_avm2: what the bitmap of a cached (row 2) or blurred (row 3) object spans, against
a plain one (row 1). Columns: the object at .25, .5 and .75 px (x and y), turned by 30 degrees, two
children of which one reaches past the other's box, and a child scaled inside its sprite.
Capture both at LOW and at HIGH.
"""
import importlib.util, math, pathlib, struct
HERE = pathlib.Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "ruffle-tests").is_dir())
spec = importlib.util.spec_from_file_location("b", ROOT / "ruffle-tests/tests/swfs/regression/avm2_layer_group_overlap_alpha/create_test_swf.py")
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
SCALES = [(0.4117, 0.5557), (0.5557, 0.4117), (0.489, 0.489), (0.5, 0.5), (0.7, 0.3), (0.3, 0.7), (0.9, 0.5), (0.35, 0.35)]

def matrix(tx, ty, a=1.0, d=1.0, r0=0.0, r1=0.0):
    w = b.BW(); w.u(1, 1); w.u(20, 5); w.sb(round(a * 65536), 20); w.sb(round(d * 65536), 20)
    if r0 or r1:
        w.u(1, 1); w.u(20, 5); w.sb(round(r0 * 65536), 20); w.sb(round(r1 * 65536), 20)
    else: w.u(0, 1)
    w.u(18, 5); w.sb(tx, 18); w.sb(ty, 18)
    return w.bytes()

def place(depth, cid, m, row=0):
    extra = (b"", b"\1", bytes([1, 1]) + struct.pack("<II", 2 << 16, 2 << 16) + bytes([1 << 3]))[row]
    return b.tag(70, bytes([0x06, (0, 0x04, 0x01)[row]]) + struct.pack("<HH", depth, cid) + m + extra)

def outline(sid, size, width):
    n, h = size * 20, width * 10
    w = b.BW(); w.u(0, 4); w.u(1, 4)
    for f in (0, 0, 1, 0, 0, 1): w.u(f, 1)
    w.u(15, 5); w.sb(0, 15); w.sb(0, 15); w.u(1, 1)
    for vertical, d in ((0, n), (1, n), (0, -n), (1, -n)):
        w.u(1, 1); w.u(1, 1); w.u(13, 4); w.u(0, 1); w.u(vertical, 1); w.sb(d, 15)
    w.u(0, 6)
    return b.tag(32, struct.pack("<H", sid) + b.rect(-h, n + h, -h, n + h) + bytes([0, 1])
                 + struct.pack("<H", width * 20) + bytes([0, 0, 0, 255]) + w.bytes())

def movie(tags, w, h, as3):
    t = [b.tag(69, bytes([8 if as3 else 0, 0, 0, 0])), b.tag(9, b"\xff\xff\xff")]
    if as3:
        abc = (struct.pack("<HH", 16, 46) + bytes(7) + bytes([1, 0, 0, 0, 0]) + bytes([0, 0, 1, 0, 0])
               + bytes([1, 0, 1, 1, 0, 1, 3, 0xD0, 0x30, 0x47, 0, 0]))
        t.append(b.tag(82, struct.pack("<I", 1) + b"\0" + abc))
    body = b.rect(0, w * 20, 0, h * 20, 16) + struct.pack("<BBH", 0, 24, 1) + b"".join(t + tags + [b.tag(1, b""), b.tag(0, b"")])
    return b"FWS" + bytes([11]) + struct.pack("<I", 8 + len(body)) + body

def strokes(as3):
    tags = [outline(1, 60, 20)]; d = 1
    for row in range(3):
        for col, (sx, sy) in enumerate(SCALES):
            tags.append(b.sprite(10 + d, [b.place2(1, 1)]))
            tags.append(place(d, 10 + d, matrix((14 + 80 * col) * 20, (14 + 80 * row) * 20, sx, sy), row)); d += 1
    return movie(tags, 640, 240, as3)

def edges(as3):
    tags = [outline(1, 60, 20), outline(2, 30, 6)]; d = 1
    c, s = math.cos(math.pi / 6), math.sin(math.pi / 6)
    for row in range(3):
        for col in range(6):
            kids = [b.place2(1, 1)]; f = [5, 10, 15, 0, 0, 0][col]; tx, ty = (20 + 80 * col) * 20 + f, (20 + 80 * row) * 20 + f
            m = matrix(tx, ty, 0.7, 0.3)
            if col == 3: m = matrix(tx + 300, ty, 0.7 * c, 0.3 * c, 0.7 * s, -0.3 * s)
            if col == 4: kids.append(place(2, 2, matrix(700, 900)))
            if col == 5: kids = [place(1, 1, matrix(0, 0, 0.7, 0.3))]; m = matrix(tx, ty)
            tags.append(b.sprite(10 + d, kids)); tags.append(place(d, 10 + d, m, row)); d += 1
    return movie(tags, 500, 250, as3)

for name, data in (("strokes_avm2", strokes(True)), ("box_edges", edges(False)), ("box_edges_avm2", edges(True))):
    (HERE / name).mkdir(exist_ok=True)
    (HERE / name / "test.swf").write_bytes(data)
    (HERE / name / "output.txt").write_text("")
    (HERE / name / "test.toml").write_text('num_ticks = 1\n\n[image_comparisons.output]\ntolerance = 0\n\n[player_options]\nwith_renderer = { optional = false, quality = "low" }\n')
