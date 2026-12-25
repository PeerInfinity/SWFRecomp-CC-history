#!/usr/bin/env python3
"""A field that gets its text only through its variable. make.py writes clip/test.swf and root/test.swf.

clip: a clip places the field and sets the variable in the same frame. root: the root sets it before it places the field.
Second field of each: the same with a starting text, as a control.
"""
# ---- shared fixture helpers (s26 w2-robustness-land) ----
import pathlib, struct, sys, zlib
HERE = pathlib.Path(sys.argv[0]).resolve().parent

def tag(code, body, force_long=False):
    if len(body) < 0x3F and not force_long:
        return struct.pack("<H", (code << 6) | len(body)) + body
    return struct.pack("<HI", (code << 6) | 0x3F, len(body)) + body

class BW:
    def __init__(s): s.bits = []
    def u(s, v, n):
        for i in range(n - 1, -1, -1): s.bits.append((v >> i) & 1)
    def sb(s, v, n): s.u(v & ((1 << n) - 1), n)
    def bytes(s):
        b = s.bits + [0] * ((-len(s.bits)) % 8)
        return bytes(int("".join(map(str, b[i:i + 8])), 2) for i in range(0, len(b), 8))

def rect(x0, x1, y0, y1, nb=16):
    w = BW(); w.u(nb, 5)
    for v in (x0, x1, y0, y1): w.sb(v, nb)
    return w.bytes()

def matrix_t(tx, ty):            # translate-only MATRIX (twips)
    w = BW(); w.u(0, 1); w.u(0, 1); w.u(16, 5); w.sb(tx, 16); w.sb(ty, 16)
    return w.bytes()

def cxform_mult(rm, gm, bm):     # CXFORM (no alpha) with mult terms only, 8.8
    w = BW(); w.u(0, 1); w.u(1, 1); w.u(10, 4)
    for v in (rm, gm, bm): w.sb(v, 10)
    return w.bytes()

def s(x): return x.encode() + b"\0"

def push(*items):
    b = b""
    for it in items:
        if it is None: b += b"\x03"
        elif isinstance(it, bool): b += b"\x05" + bytes([1 if it else 0])
        elif isinstance(it, str): b += b"\x00" + s(it)
        elif isinstance(it, int): b += b"\x07" + struct.pack("<i", it)
    return b"\x96" + struct.pack("<H", len(b)) + b

GETVAR, SETVAR, GETMEM, SETMEM, ADD2, TRACE, STOP, PLAY, POP = (
    b"\x1c", b"\x1d", b"\x4e", b"\x4f", b"\x47", b"\x26", b"\x07", b"\x06", b"\x17")
CALLM, CALLF, NEWOBJ, TYPEOF, RETURN = b"\x52", b"\x3d", b"\x40", b"\x44", b"\x3e"
SHOW = tag(1, b"")
def doaction(a): return tag(12, a + b"\0")
def v(n): return push(n) + GETVAR
def g(code, prop): return code + push(prop) + GETMEM
def callm(obj_code, meth, *args):
    return push(*reversed(args), len(args)) + obj_code + push(meth) + CALLM
def callf(name, *args):
    return push(*reversed(args), len(args), name) + CALLF
def line(*parts):
    c = push(parts[0]) if isinstance(parts[0], str) else parts[0]
    for p in parts[1:]:
        c += (push(p) if isinstance(p, str) else p) + ADD2
    return c + TRACE

def square_records(W, H, fillbits=1, x0=0, y0=0):
    w = BW(); w.u(fillbits, 4); w.u(0, 4)
    nb = 16
    w.u(0, 1); w.u(0, 1); w.u(0, 1); w.u(0, 1); w.u(1, 1); w.u(1, 1)  # fs1, moveto
    w.u(nb, 5); w.sb(x0, nb); w.sb(y0, nb)
    w.u(1, fillbits)
    def edge(dx, dy):
        w.u(1, 1); w.u(1, 1); w.u(nb - 2, 4)
        if dy == 0: w.u(0, 1); w.u(0, 1); w.sb(dx, nb)
        else: w.u(0, 1); w.u(1, 1); w.sb(dy, nb)
    edge(W, 0); edge(0, H); edge(-W, 0); edge(0, -H)
    w.u(0, 6)
    return w.bytes()

def shape_rect(sid, wpx, hpx, rgb):
    W, H = wpx * 20, hpx * 20
    b = struct.pack("<H", sid) + rect(0, W, 0, H)
    b += bytes([1, 0x00]) + bytes(rgb) + b"\x00"   # 1 solid fill, 0 line styles
    b += square_records(W, H, 1)
    return tag(2, b)

def sprite(sid, frames):
    return tag(39, struct.pack("<HH", sid, len(frames)) + b"".join(f + SHOW for f in frames) + tag(0, b""), force_long=True)

def write_swf(defs_and_frames, nframes, w=200, h=150, version=8, bg=b"\xff\xff\xff"):
    body = tag(69, struct.pack("<I", 0)) + tag(9, bg) + defs_and_frames + tag(0, b"")
    hdr = rect(0, w * 20, 0, h * 20) + struct.pack("<HH", 30 << 8, nframes)
    out = sys.argv[1] if len(sys.argv) > 1 else str(HERE / "test.swf")
    open(out, "wb").write(b"FWS" + bytes([version]) + struct.pack("<I", 8 + len(hdr) + len(body)) + hdr + body)

def cxformwa_mult(rm, gm, bm, am):   # CXFORMWITHALPHA, mult terms only (8.8)
    w = BW(); w.u(0, 1); w.u(1, 1); w.u(10, 4)
    for x in (rm, gm, bm, am): w.sb(x, 10)
    return w.bytes()

def place2(flags, depth, cid=None, mat=None, cx=None, name=None):
    b = bytes([flags]) + struct.pack("<H", depth)
    if cid is not None: b += struct.pack("<H", cid)
    if mat is not None: b += mat
    if cx is not None: b += cx
    if name is not None: b += s(name)
    return tag(26, b)
# ---- fixture ----
def outline(contours):
    w = BW(); w.u(1, 4); w.u(0, 4)
    nb, first = 16, True
    for x, y, edges in contours:
        w.u(0, 1); w.u(0, 2); w.u(1 if first else 0, 1); w.u(0, 1); w.u(0 if (x, y) == (0, 0) else 1, 1)
        if (x, y) != (0, 0): w.u(nb, 5); w.sb(x, nb); w.sb(y, nb)
        if first: w.u(1, 1)
        first = False
        for dx, dy in edges:
            w.u(3, 2); w.u(nb - 2, 4); w.u(0, 1); w.u(0 if dy == 0 else 1, 1); w.sb(dx or dy, nb)
    w.u(0, 6)
    return w.bytes()

def box(x, y, w, h): return (x, y, [(0, h), (w, 0), (0, -h), (-w, 0)])

GLYPHS = [("i", outline([box(0, 0, 200, -400), box(0, -700, 200, 150)])),
          ("l", outline([box(100, -700, 200, 700)]))]

def font2(fid, name, adv):
    n = len(GLYPHS); at, off = 2 * (n + 1), b""
    for _, q in GLYPHS: off += struct.pack("<H", at); at += len(q)
    b = struct.pack("<HBB", fid, 0x80 | 0x04, 0) + bytes([len(name)]) + name.encode()
    b += struct.pack("<H", n) + off + struct.pack("<H", at) + b"".join(q for _, q in GLYPHS)
    b += b"".join(struct.pack("<H", ord(c)) for c, _ in GLYPHS)
    b += struct.pack("<hhh", 900, 200, 0) + struct.pack("<h", adv) * n + rect(0, 400, -700, 0) * n + struct.pack("<H", 0)
    return tag(48, b, force_long=True)

def edittext(cid, fid, w, h, px, var, text):
    b = struct.pack("<H", cid) + rect(0, w * 20, 0, h * 20)
    b += bytes([(0x80 if text else 0) | 0x08 | 0x04 | 0x01, 0x10 | 0x01]) + struct.pack("<HH", fid, px * 20) + bytes([0, 0, 0, 255])
    return tag(37, b + s(var) + (s(text) if text else b""), force_long=True)

def static_text(cid, fid, px, adv, text):
    w = BW(); w.u(0, 2); w.u(0, 6)
    b = struct.pack("<H", cid) + rect(0, 2000, -600, 100) + w.bytes() + bytes([8, 16])
    b += bytes([(0x80 if text else 0) | 0x08 | 0x04]) + struct.pack("<H", fid) + bytes([200, 0, 0]) + struct.pack("<H", px * 20) + bytes([len(text)])
    w = BW()
    for c in text: w.u([k for k, _ in GLYPHS].index(c), 8); w.sb(adv * px * 20 // 1024, 16)
    return tag(11, b + w.bytes() + b"\0", force_long=True)


fields = font2(1, "F", 512) + edittext(20, 1, 90, 40, 15, "txt", None) + edittext(21, 1, 90, 40, 15, "other", "lilil")
put = place2(0x06, 1, cid=20, mat=matrix_t(200, 200)) + place2(0x06, 2, cid=21, mat=matrix_t(200, 1000))
setit = doaction(push("txt", "lilil") + SETVAR)
for name, body, n in (("clip", fields + sprite(30, [put + setit]) + place2(0x06, 1, cid=30, mat=matrix_t(0, 0)) + doaction(STOP) + SHOW, 1),
                      ("root", fields + setit + put + doaction(STOP) + SHOW, 1)):
    (HERE / name).mkdir(exist_ok=True)
    sys.argv[1:] = [str(HERE / name / "test.swf")]
    write_swf(body, n, w=130, h=90, version=6)
    (HERE / name / "test.toml").write_text("num_ticks = 1\n\n[image_comparisons.output]\ntolerance = 0\n\n[player_options]\nwith_renderer = { optional = false }\n")
    (HERE / name / "output.txt").write_text("")
