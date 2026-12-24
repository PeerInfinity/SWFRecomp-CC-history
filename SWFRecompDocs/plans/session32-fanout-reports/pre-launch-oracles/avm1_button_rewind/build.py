#!/usr/bin/env python3
"""Buttons in a rewind (w3-oracle-followups request 4), from the generator of s31 w2-init-action-order-oracle/build.py.
over: the button's unnamed child clip is in the over state only. two: two unnamed clips in every state. named: a named button with one unnamed clip.
Each `_control` twin never goes back. usage: build.py <s31 w2-init-action-order-oracle dir>"""
import os, struct, sys, types
src = open(os.path.join(sys.argv[1], "build.py")).read().split("out = {}")[0]
B = types.ModuleType("B"); B.__file__ = os.path.join(sys.argv[1], "build.py"); exec(src, B.__dict__)
def rec(state, depth): return bytes([state]) + struct.pack("<HH", 1, depth) + b"\0" + b"\0"
def button(records): return B.tag(34, struct.pack("<HBH", 3, 0, 0) + b"".join(records) + b"\0")
name_trace = B.sprite(5, 1, B.do(B.trace_label("probe clip: ", B.get("this._name")) + B.act(0x07)) + B.SHOW)
for kind, recs, name in (("over", [rec(2, 1)], None), ("two", [rec(15, 1), rec(15, 2)], None), ("named", [rec(15, 1)], "btn"), ("hitonly", [rec(8, 1)], None)):
    jump = B.push("done", 1) + B.act(0x1D) + B.act(0x81, struct.pack("<H", 1)) + B.act(0x06)
    once = B.get("done") + B.act(0x9D, struct.pack("<h", len(jump))) + jump
    for suffix, code in (("", once), ("_control", b"")):
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), kind + suffix); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "test.swf"), "wb").write(B.swf(7, 5, B.BG + B.sprite(1) + button(recs) + name_trace + B.place(3, 1, name)
            + B.SHOW + B.SHOW + B.do(code) + B.SHOW + B.place(5, 5) + B.do(B.act(0x07)) + B.SHOW + B.SHOW + B.tag(0)))
        open(os.path.join(d, "test.toml"), "w").write("num_ticks = 12\n")
