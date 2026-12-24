#!/usr/bin/env python3
"""Builds the Flash Player 32 oracle SWFs of w2-init-action-order (no assets, stdlib only).

init_proto_v{6,7,8}.swf   what `__proto__` of a clip placed in the same frame reads inside an init action
init_onconstruct_v7.swf   does an INHERITED onConstruct run for a clip the timeline places
rewind_numbers_{sprite,button,text}[_control].swf   does a replayed Place of an unnamed surviving object use an instance number
"""
import os, struct
HERE = os.path.dirname(os.path.abspath(__file__))

def tag(code, body=b""):
    if len(body) < 63: return struct.pack("<H", code << 6 | len(body)) + body
    return struct.pack("<HI", code << 6 | 63, len(body)) + body
def swf(version, frames, body):
    head = bytes([0x78, 0, 5, 0x5F, 0, 0, 0x0F, 0xA0, 0]) + struct.pack("<HH", 12 << 8, frames)
    data = head + body
    return b"FWS" + bytes([version]) + struct.pack("<I", 8 + len(data)) + data

# ---- AVM1 bytecode ----
def act(op, body=b""): return bytes([op]) + (struct.pack("<H", len(body)) + body if op >= 0x80 else b"")
def push(*vals):
    b = b""
    for v in vals: b += b"\x00" + v.encode() + b"\0" if isinstance(v, str) else b"\x07" + struct.pack("<i", v)
    return act(0x96, b)
def get(path):
    names = path.split("."); out = push(names[0]) + act(0x1C)
    for n in names[1:]: out += push(n) + act(0x4E)
    return out
def trace_label(label, expr): return push(label) + expr + act(0x47) + act(0x26)
def trace_eq(label, a, b): return trace_label(label, get(a) + get(b) + act(0x49))
def func(body): return act(0x9B, b"\0" + struct.pack("<HH", 0, len(body))) + body
END = b"\0"

SHOW = tag(1)
def sprite(cid, frames=1, body=SHOW): return tag(39, struct.pack("<HH", cid, frames) + body + tag(0))
def place(cid, depth, name=None):
    flags = 2 | 4 | (32 if name else 0)
    return tag(26, bytes([flags]) + struct.pack("<HH", depth, cid) + b"\0" + (name.encode() + b"\0" if name else b""))
def init(cid, code): return tag(59, struct.pack("<H", cid) + code + END)
def do(code): return tag(12, code + END)
BG = tag(9, b"\xff\xff\xff")

out = {}
for v in (6, 7, 8):
    code = b"".join(trace_eq(f"{n}: ", f"{c}.__proto__", p) for n, c, p in [
        ("1 a is Object.prototype", "a", "Object.prototype"),
        ("2 a is Object.prototype", "a", "Object.prototype"),
        ("3 b is Object.prototype", "b", "Object.prototype"),
        ("4 c is MovieClip.prototype (names MovieClip after the read)", "c", "MovieClip.prototype"),
        ("5 d is Object.prototype (MovieClip already named)", "d", "Object.prototype"),
        ("6 a is MovieClip.prototype", "a", "MovieClip.prototype")])
    out[f"init_proto_v{v}"] = swf(v, 2, BG + sprite(1) + sprite(2)
        + b"".join(place(1, i + 1, n) for i, n in enumerate("abcd")) + init(2, code)
        + do(trace_eq("7 frame script, e is Object.prototype: ", "e.__proto__", "Object.prototype"))
        + place(1, 9, "e") + SHOW + SHOW + tag(0))
handler = push("inherited onConstruct ") + get("this") + act(0x47) + act(0x26)
out["init_onconstruct_v7"] = swf(7, 2, BG + sprite(1) + sprite(2) + place(1, 1, "a") + place(1, 2, "b")
    + init(2, push("init") + act(0x26) + get("MovieClip.prototype") + push("onConstruct") + func(handler) + act(0x4F))
    + do(push("frame 1 script") + act(0x26)) + SHOW + place(1, 3, "c") + do(push("frame 2 script") + act(0x26))
    + SHOW + tag(0))
# Frame 3 goes back to frame 2 once, so frame 1's unnamed object is replayed and survives; frame 4 places an
# unnamed clip whose name shows how many numbers were used.
button = tag(34, struct.pack("<HBH", 3, 0, 0) + bytes([0x0F]) + struct.pack("<HH", 1, 1) + b"\0" + b"\0" + b"\0")
text = tag(37, struct.pack("<H", 4) + bytes([0x50, 0, 0x64, 0, 0x64, 0]) + bytes([0x00, 0x00]) + b"\0")
name_trace = sprite(5, 1, do(trace_label("probe clip: ", get("this._name")) + act(0x07)) + SHOW)
for kind, cid in (("sprite", 1), ("button", 3), ("text", 4)):
    jump = push("done", 1) + act(0x1D) + act(0x81, struct.pack("<H", 1)) + act(0x06)
    once = get("done") + act(0x9D, struct.pack("<h", len(jump))) + jump
    for suffix, code in (("", once), ("_control", b"")):  # the control never goes back
        out[f"rewind_numbers_{kind}{suffix}"] = swf(7, 5, BG + sprite(1) + button + text + name_trace + place(cid, 1)
            + SHOW + SHOW + do(code) + SHOW + place(5, 5) + do(act(0x07)) + SHOW + SHOW + tag(0))
for n, d in out.items(): open(os.path.join(HERE, n + ".swf"), "wb").write(d)
