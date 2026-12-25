#!/usr/bin/env python3
"""Write unload/a.swf and b.swf: 4-frame AVM1 movies (SWF 7, 24 fps) that trace each frame, onEnterFrame and a 40 ms setInterval.
c.swf stops itself in frame 2 and has neither."""
import pathlib, struct
HERE = pathlib.Path(__file__).resolve().parent
_b = "01101" + "".join(format(v, "013b") for v in (0, 4000, 0, 3000))    # 200 x 150 px
RECT = int(_b.ljust(64, "0"), 2).to_bytes(8, "big")[:(len(_b) + 7) // 8]
def tag(c, b=b""): return struct.pack("<HI", c << 6 | 63, len(b)) + b
def push(*v):
    b = b"".join(b"\0" + x.encode() + b"\0" if isinstance(x, str) else b"\7" + struct.pack("<i", x) for x in v)
    return b"\x96" + struct.pack("<H", len(b)) + b
def trace(s): return push(s) + b"\x26"
def func(body):   # anonymous DefineFunction without parameters
    h = b"\0" + struct.pack("<H", 0) + struct.pack("<H", len(body))
    return b"\x9b" + struct.pack("<H", len(h)) + h + body
for n in "abc":
    f1 = push("_root") + b"\x1c" + push("onEnterFrame") + func(trace(n + " tick")) + b"\x4f"
    # if (!started) { started = 1; setInterval(f, 1); }
    body = push("started", 1) + b"\x1d" + push(40) + func(trace(n + " timer")) + push(2, "setInterval") + b"\x3d\x17"
    f1 += push("started") + b"\x1c" + b"\x9d" + struct.pack("<Hh", 2, len(body)) + body
    out = struct.pack("<HH", 24 << 8, 4) + tag(69, b"\0\0\0\0")
    for i in range(1, 5):
        out += tag(12, trace(f"{n}{i}") + (f1 if i == 1 and n != "c" else b"\x07" if i == 2 and n == "c" else b"") + b"\0") + tag(1)
    out = RECT + out + tag(0)
    (HERE / "unload" / (n + ".swf")).write_bytes(b"FWS\7" + struct.pack("<I", len(out) + 8) + out)
