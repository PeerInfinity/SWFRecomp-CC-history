#!/usr/bin/env python3
"""Probes of w1-button-events. From the root of SWFRecomp-CC:

    python3 SWFRecompDocs/plans/session34-fanout-reports/w1-button-events/make_probes.py OUTDIR

where         traces "at x y" (_xmouse, _ymouse of the root) at every mouse move
where_origin  the same with a frame rectangle that starts at -30,20 px
acts          what a game sees: a root that prints each frame, a button that sends it on, and
              after it a second screen with another button in the same place
many_N        N clips with a shape in a clip, and 40 buttons over them: what the mouse costs
"""
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "ruffle-tests/tests/swfs/regression/_lib"))
import avm1asm as A  # noqa: E402

TOML = "num_ticks = 5\n"


def fn(body):
    head = b"\0" + struct.pack("<H", 0) + struct.pack("<H", len(body))
    return b"\x9b" + struct.pack("<H", len(head)) + head + body


def swf(path, frames, x0=0, y0=0, w=200, h=200, version=8, rate=20):
    b = A.Bits().u(16, 5)
    for v in (x0, x0 + w, y0, y0 + h):
        b.s(v * 20, 16)
    body = b.bytes() + struct.pack("<HH", rate * 256, len(frames)) + A.tag(9, b"\xff\xff\xff")
    body += b"".join(f + A.show_frame() for f in frames) + A.end_tag()
    path.mkdir(parents=True, exist_ok=True)
    (path / "test.swf").write_bytes(b"FWS" + bytes([version]) + struct.pack("<I", len(body) + 8) + body)
    (path / "test.toml").write_text(TOML)
    (path / "output.txt").write_text("ready\n")


def button(bid, shape, label, acts):
    """DefineButton2: acts = [(condition, name, actions)]."""
    body = b""
    for i, (flag, w, more) in enumerate(acts):
        b = struct.pack("<H", flag) + A.trace_str("  %s on(%s)" % (label, w)) + more + b"\0"
        body += struct.pack("<H", 0 if i == len(acts) - 1 else 2 + len(b)) + b
    recs = bytes([0x0F]) + struct.pack("<HH", shape, 1) + b"\0\0" + b"\0"
    return A.tag(34, struct.pack("<HBH", bid, 0, 2 + len(recs)) + recs + body)


def acts(out):
    """Frame 1: `go` at 20,20 (on release: play) and `plain` at 120,20. Frames 2, 3: the root plays.
    Frame 4: stop, a second button where `go` was."""
    conds = [(1, "rollOver"), (2, "rollOut"), (4, "press"), (8, "release"), (0x10, "dragOut"), (0x20, "dragOver"), (0x40, "releaseOutside"), (0x80, "idle to down")]
    b = lambda bid, label, on=None, do=b"": button(bid, 1, label, [(f, w, do if w == on else b"") for f, w in conds])
    root = A.get_var("_root")
    each = A.set_member(root, "onEnterFrame", fn(A.trace_expr("  frame ", A.get_path("_root", "_currentframe"))))
    lib = A.define_shape_rect(1, 60, 60) + b(2, "go", "release", A.PLAY) + b(3, "plain") + b(4, "next")
    swf(out / "acts", [
        lib + A.place_object2(1, 2, name="go", tx=400, ty=400) + A.place_object2(2, 3, name="plain", tx=2400, ty=400)
        + A.do_action(each + A.trace_str("ready") + A.STOP),
        A.do_action(A.trace_str("  script of 2")),
        A.do_action(A.trace_str("  script of 3")),
        A.remove_object2(1) + A.place_object2(3, 4, name="next", tx=400, ty=400) + A.do_action(A.trace_str("  script of 4") + A.STOP),
    ])


def many(out, n):
    ids = A.define_shape_rect(1, 60, 60) + A.define_shape_rect(2, 4, 4) + A.define_sprite(5, [A.place_object2(1, 2, tx=0, ty=0)])
    ids += button(3, 1, "b", [(1, "rollOver", b""), (2, "rollOut", b"")])
    at = lambda i: dict(tx=(i * 7 % 196) * 20, ty=(i * 11 % 196) * 20)
    body = b"".join(A.place_object2(i + 1, 5, name="c%d" % i, **at(i)) for i in range(n))
    body = ids + A.define_sprite(6, [body]) + A.place_object2(1, 6, name="holder", tx=0, ty=0)
    body += b"".join(A.place_object2(i + 2, 3, name="b%d" % i, **at(i * 5)) for i in range(40))
    swf(out / ("many_%d" % n), [body + A.do_action(A.trace_str("ready") + A.STOP)], rate=30)


def main(out):
    for n in (400, 800, 1600):
        many(out, n)
    acts(out)
    root = A.get_var("_root")
    code = A.set_member(root, "onMouseMove", fn(A.trace_expr("at ", A.get_path("_root", "_xmouse"), " ", A.get_path("_root", "_ymouse"))))
    code += A.trace_str("ready") + A.STOP
    shape = A.define_shape_rect(1, 200, 200, (200, 220, 255))
    for name, x0, y0 in (("where", 0, 0), ("where_origin", -30, 20)):
        swf(out / name, [shape + A.place_object2(1, 1, tx=x0 * 20, ty=y0 * 20) + A.do_action(code)], x0, y0)


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
