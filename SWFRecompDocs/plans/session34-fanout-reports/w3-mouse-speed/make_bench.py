#!/usr/bin/env python3
"""Bench movies of w3-mouse-speed. From the root of SWFRecomp-CC:

    python3 SWFRecompDocs/plans/session34-fanout-reports/w3-mouse-speed/make_bench.py OUTDIR [FRAMES]

clips_N       N clips made by attachMovie in a holder that stands in a second one; of every 16, four
              stand in clips of createEmptyMovieClip that are nested four deep (so N / 4 clips
              more). 40 of the N, drawn four times as large, have onRollOver, onRollOut, onPress and
              onRelease; each clip and holder has one property of its own; an attached menu holds
              10 buttons. The mouse moves in every frame, and goes down and up in every tenth.
clips_N_rest  the same movie, the mouse at rest after one move

A second argument gives the number of frames (40): under valgrind the renderer takes the time.
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "ruffle-tests/tests/swfs/regression/_lib"))
import avm1asm as A  # noqa: E402

LESS2, NOT, MODULO, MULTIPLY = b"\x48", b"\x12", b"\x3f", b"\x0c"
TICKS = int(sys.argv[2]) if len(sys.argv) > 2 else 40


def fn(body):
    head = b"\0" + struct.pack("<H", 0) + struct.pack("<H", len(body))
    return b"\x9b" + struct.pack("<H", len(head)) + head + body


def button(bid, shape):
    conds = [(1, "over"), (2, "out"), (4, "down"), (8, "up")]
    body = b""
    for i, (flag, w) in enumerate(conds):
        b = struct.pack("<H", flag) + A.trace_str("button " + w) + b"\0"
        body += struct.pack("<H", 0 if i == len(conds) - 1 else 2 + len(b)) + b
    recs = bytes([0x0F]) + struct.pack("<HH", shape, 1) + b"\0\0" + b"\0"
    return A.tag(34, struct.pack("<HBH", bid, 0, 2 + len(recs)) + recs + body)


def export(cid, name):
    return A.tag(56, struct.pack("<HH", 1, cid) + name.encode() + b"\0")


def when(cond, body):
    return cond + NOT + A.if_(len(body)) + body


def bench(n):
    i, last, hold = A.get_var("i"), A.get_var("last"), A.get_var("hold")
    mod = lambda a, m: a + A.push(m) + MODULO
    pos = lambda k: mod(i + A.push(k) + MULTIPLY, 390)
    name = A.concat("c", i)
    add = lambda where, x, y: (
        A.set_var("last", A.call_method(where, "attachMovie", "cell", name, i + A.push(1) + A.ADD2, discard=False))
        + A.set_member(last, "_x", x) + A.set_member(last, "_y", y))
    at = A.get_var("at")
    chain = when(mod(i, 16) + A.push(0) + A.EQUALS2, A.set_var("at", hold))
    chain += A.set_var("at", A.call_method(at, "createEmptyMovieClip", A.concat("e", i), i + A.push(1) + A.ADD2, discard=False))
    chain += A.set_member(at, "id", i) + add(at, pos(7), pos(11))
    nested = mod(i, 16) + A.push(4) + LESS2                          # 0..3 of 16
    body = A.set_var("in", nested) + when(A.get_var("in") + NOT, add(hold, pos(7), pos(11))) + when(A.get_var("in"), chain)
    body += A.set_member(last, "id", i)
    on = lambda w: fn(A.trace_expr(w + " ", A.get_path("this", "_name")))
    body += when(mod(i, n // 40) + A.push(5) + A.EQUALS2, b"".join(
        A.set_member(last, m, on(w)) for m, w in (("onRollOver", "over"), ("onRollOut", "out"), ("onPress", "press"), ("onRelease", "release")))
        + A.set_member(last, "_xscale", 400) + A.set_member(last, "_yscale", 400))
    body += A.set_var("i", i + A.push(1) + A.ADD2)
    test = i + A.push(n) + LESS2 + NOT
    loop = test + A.if_(len(body) + 5) + body
    loop += A.jump(-(len(loop) + 5))
    root = A.get_var("_root")
    code = A.set_var("outer", A.call_method(root, "createEmptyMovieClip", "outer", 5, discard=False))
    code += A.set_var("hold", A.call_method(A.get_var("outer"), "createEmptyMovieClip", "hold", 1, discard=False))
    code += A.set_member(A.get_var("outer"), "id", 1) + A.set_member(hold, "id", 2) + A.set_var("i", 0) + loop
    code += A.call_method(root, "attachMovie", "menu", "menu", 9) + A.trace_str("ready") + A.STOP
    lib = A.define_shape_rect(1, 8, 8) + A.define_shape_rect(2, 30, 14, (0, 0, 200)) + A.define_sprite(3, [A.place_object2(1, 1, tx=0, ty=0)])
    lib += button(4, 2) + A.define_sprite(5, [b"".join(A.place_object2(k + 1, 4, name="b%d" % k, tx=(20 + 36 * k) * 20, ty=100 * 20) for k in range(10))])
    return lib + export(3, "cell") + export(5, "menu") + A.do_action(code)


def main(out):
    for n in (400, 1600):
        for rest in (0, 1):
            d = out / ("clips_%d%s" % (n, "_rest" * rest))
            d.mkdir(parents=True, exist_ok=True)
            A.swf_file(d / "test.swf", [bench(n)], w=400, h=400)
            (d / "test.toml").write_text("num_ticks = %d\n" % TICKS)
            (d / "output.txt").write_text("ready\n")
            ev = [{"type": "Wait"}, {"type": "Wait"}]
            for t in range(TICKS - 4):
                if not rest or t == 0:
                    ev.append({"type": "MouseMove", "pos": [20 + 9 * t, 20 + (t * 37) % 340]})
                if not rest and t % 10 == 4:
                    ev += [{"type": "MouseDown", "pos": ev[-1]["pos"], "btn": "Left"}, {"type": "MouseUp", "pos": ev[-1]["pos"], "btn": "Left"}]
                ev.append({"type": "Wait"})
            (d / "input.json").write_text(json.dumps(ev) + "\n")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
