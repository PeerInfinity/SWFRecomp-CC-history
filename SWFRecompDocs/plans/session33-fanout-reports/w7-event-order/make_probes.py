#!/usr/bin/env python3
"""AVM1 probes of w7-event-order. From the root of SWFRecomp-CC:

    python3 SWFRecompDocs/plans/session33-fanout-reports/w7-event-order/make_probes.py OUTDIR

w7_loads_clips   several loadClips in one script, into clips, with and without a loadMovie
w7_loads_levels  the same into levels, with a failed load, from two scripts of a tick
w7_hit_moves     hitTest, all forms, in the frame in which a tag, a parent, a goto or a script moves a clip
w7_hit_events    which event sees the new place first
w7_mouse_order   order of move, roll, press, release and drag events (plays input.json)
w7_mouse_still   clips move under a mouse that rests: rollOver and _droptarget (plays input.json)
w7_loads_when    in which slot of a tick one loadClip or loadMovie arrives: from frame 1, later, onEnterFrame, onLoadInit, a stopped root
w7_loads_first   a loadMovie in frame 1, a loadClip in frames 2 and 3
w7_mouse_drag    a dragged clip's place and _droptarget, by event (plays input.json)
w7_mouse_rolls   w7_mouse_order without Mouse listeners, whose place among the rolls is a race in Flash
w7_mouse_rest    w7_mouse_still, silent until the button is let go: the frames before that are not counted
w7_mouse_pull    w7_mouse_drag without a listener
w7_mouse_cover   what hides what: clips with clip events only, clips with methods, buttons, overlapping and nested (plays input.json)
w7_mouse_let_go  releaseOutside and release of clip events, let go inside, outside, over another clip, after a move by script (plays input.json)
w7_mouse_menu    TrackAsMenu of buttons, trackAsMenu of buttons and clips: the button is held across all of them (plays input.json)
w7_mouse_carry   a dragged clip in a parent that a tag or a script moves; dragged and moved by a script; with bounds (plays input.json)
w7_empty_bounds  getBounds of an empty clip seen from turned, scaled and nested clips
"""
import json
import math
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "ruffle-tests/tests/swfs/regression/_lib"))
import avm1asm as A  # noqa: E402
from avm1asm import call_method as call, concat, get_path as path, get_var as var, push, set_member, set_var, trace_expr  # noqa: E402

UNDEF = b"\x96\x01\x00\x03"
RETURN = b"\x3e"
ROOTV = var("_root")
R = lambda *p: path("_root", *p)


def fn(body, params=()):
    """function (params) { body } as a value."""
    head = b"\0" + struct.pack("<H", len(params)) + b"".join(p.encode() + b"\0" for p in params) + struct.pack("<H", len(body))
    return b"\x9b" + struct.pack("<H", len(head)) + head + body


def new(cls):
    return push(0, cls) + b"\x40"


def callf(name, *args):
    """name(args) with a function of the root."""
    return call(ROOTV, name, *args)


def matrix(a=1.0, b=0.0, c=0.0, d=1.0, tx=0, ty=0):
    """MATRIX; tx, ty in px."""
    bits = A.Bits()

    def pair(p, q):
        p, q = round(p * 65536), round(q * 65536)
        n = max(abs(p).bit_length(), abs(q).bit_length()) + 1
        bits.u(1, 1).u(n, 5).s(p, n).s(q, n)
    pair(a, d) if (a, d) != (1, 1) else bits.u(0, 1)
    pair(b, c) if (b, c) != (0, 0) else bits.u(0, 1)
    tx, ty = round(tx * 20), round(ty * 20)
    n = max(abs(tx).bit_length(), abs(ty).bit_length(), 1) + 1
    bits.u(n, 5).s(tx, n).s(ty, n)
    return bits.bytes()


def place(depth, cid=None, name=None, move=False, events=None, **m):
    flags = (1 if move else 0) | (2 if cid is not None else 0) | 4 | (0x20 if name else 0) | (0x80 if events else 0)
    d = struct.pack("<BH", flags, depth) + (struct.pack("<H", cid) if cid is not None else b"") + matrix(**m)
    d += name.encode() + b"\0" if name else b""
    if events:
        d += struct.pack("<HI", 0, sum(f for f, _ in events))
        for f, body in events:
            d += struct.pack("<II", f, len(body) + 1) + body + b"\0"
        d += struct.pack("<I", 0)
    return A.tag(26, d)


def empty(p, n, d):
    return call(path(*p) if isinstance(p, tuple) else p, "createEmptyMovieClip", n, d)


def attach(p, lib, n, d):
    return call(path(*p) if isinstance(p, tuple) else p, "attachMovie", lib, n, d)


def export(cid, name):
    return A.tag(56, struct.pack("<HH", 1, cid) + name.encode() + b"\0")


def put(c, **kw):
    return b"".join(set_member(c, k, v) for k, v in kw.items())


THIS = var("this")
CHILD = [A.do_action(trace_expr("    ", THIS, " c1")), A.do_action(trace_expr("    ", THIS, " c2") + A.STOP)]


# ------------------------------------------------------------------ loads
def listeners(names):
    s = b""
    for n in names:
        s += set_var("o" + n, new("Object")) + set_var("l" + n, new("MovieClipLoader"))
        for e, extra in (("onLoadStart", None), ("onLoadProgress", ("a", "b")), ("onLoadComplete", None), ("onLoadInit", None), ("onLoadError", ("a",))):
            body = trace_expr("  %s %s " % (n, e), var("t"), *sum(([" ", var(x)] for x in extra or ()), []))
            s += set_member(var("o" + n), e, fn(body, ("t",) + (extra or ())))
        s += call(var("l" + n), "addListener", var("o" + n))
    return s


def lc(l, target, url="child.swf"):
    return call(var("l" + l), "loadClip", url, target if isinstance(target, int) else R(target))


def lm(target, url="child.swf"):
    return call(R(target), "loadMovie", url)


def lmnum(level, url="child.swf"):
    return push(url, "_level%d" % level) + A._rec(0x9A, b"\0")


def loads(cases, gap=8, sprite=None):
    """Each case: (label, clips to make, code). One case every `gap` frames; the clips are made two frames before."""
    n = 4 + gap * len(cases)
    code = [b""] * n
    code[0] = listeners("XY")
    for i, (label, clips, body) in enumerate(cases):
        at = 3 + gap * i
        code[at - 2] += b"".join(empty(("_root",), c, 10 * (i + 1) + k) for k, c in enumerate(clips))
        code[at] += A.trace_str("== " + label) + body
    frames = [A.do_action(c + A.trace_str("p%d" % (k + 1)) + (A.trace_str("done") + A.STOP if k == n - 1 else b"")) for k, c in enumerate(code)]
    return frames, n + 1


def loads_clips():
    c = [("two loadClips", ("a1", "b1"), lc("X", "a1") + lc("X", "b1")),
         ("two loadClips, the newer clip first", ("a2", "b2"), lc("X", "b2") + lc("X", "a2")),
         ("three loadClips", ("a3", "b3", "c3"), lc("X", "a3") + lc("X", "b3") + lc("X", "c3")),
         ("two loaders", ("a4", "b4"), lc("X", "a4") + lc("Y", "b4")),
         ("two loaders, three loads", ("a5", "b5", "c5"), lc("Y", "a5") + lc("X", "b5") + lc("Y", "c5")),
         ("loadMovie, loadClip, loadClip", ("t6", "a6", "b6"), lm("t6") + lc("X", "a6") + lc("X", "b6")),
         ("loadClip, loadMovie, loadClip", ("a7", "t7", "b7"), lc("X", "a7") + lm("t7") + lc("X", "b7")),
         ("loadClip, loadClip, loadMovie, loadMovie", ("a8", "b8", "t8", "u8"), lc("X", "a8") + lc("X", "b8") + lm("t8") + lm("u8")),
         ("two loadMovies", ("t9", "u9"), lm("t9") + lm("u9")),
         ("one loadClip", ("a10",), lc("X", "a10"))]
    return loads(c)


def loads_levels():
    c = [("loadClip 1, loadClip 2", (), lc("X", 1) + lc("X", 2)),
         ("loadClip 4, loadClip 3", (), lc("X", 4) + lc("X", 3)),
         ("loadMovieNum 5, loadClip 6", (), lmnum(5) + lc("X", 6)),
         ("loadClip 7, loadMovieNum 8", (), lc("X", 7) + lmnum(8)),
         ("loadClip a, loadClip 9, loadClip b", ("a1", "b1"), lc("X", "a1") + lc("X", 9) + lc("X", "b1")),
         ("loadMovie t, loadClip 10, loadClip a", ("t2", "a2"), lm("t2") + lc("X", 10) + lc("X", "a2")),
         ("loadMovieNum 11, loadMovie t, loadClip a", ("t3", "a3"), lmnum(11) + lm("t3") + lc("X", "a3")),
         ("loadClip a, a missing file, loadClip c", ("a4", "b4", "c4"), lc("X", "a4") + lc("X", "b4", "none.swf") + lc("X", "c4")),
         ("loadMovie t, a missing file, loadClip c", ("t5", "b5", "c5"), lm("t5") + lc("X", "b5", "none.swf") + lc("X", "c5")),
         ("two loadClips into one clip", ("a6",), lc("X", "a6") + lc("X", "a6")),
         ("loadMovieNum 12, loadMovieNum 13", (), lmnum(12) + lmnum(13))]
    return loads(c)


def when(code, n, more=b""):
    """n frames; the root traces its enterFrame and every frame."""
    ef = set_member(ROOTV, "onEnterFrame", fn(A.trace_str("ef") + call(ROOTV, "extra")))
    frames = [A.do_action((listeners("X") + ef + more if k == 0 else b"") + code.get(k + 1, b"") + A.trace_str("p%d" % (k + 1))
                          + (A.trace_str("done") + set_member(ROOTV, "onEnterFrame", UNDEF) + A.STOP if k == n - 1 else b"")) for k in range(n)]
    return frames, n + 1


def loads_when():
    mk = lambda *names: b"".join(empty(("_root",), x, 20 + i + 10 * ord(x[0])) for i, x in enumerate(names))
    once = lambda body: set_member(ROOTV, "extra", fn(set_member(ROOTV, "extra", UNDEF) + body))
    chain = set_member(var("oX"), "onLoadInit", fn(trace_expr("  X onLoadInit chains ", var("t")) + lc("X", "a5") + set_member(var("oX"), "onLoadInit", fn(trace_expr("  X onLoadInit ", var("t")), ("t",))), ("t",)))
    return when({1: mk("a1", "a2", "a3", "a4", "a5", "a6", "t1", "t2") + A.trace_str("loadClip a1") + lc("X", "a1"),
                 8: A.trace_str("loadClip a2") + lc("X", "a2"), 14: A.trace_str("loadMovie t1") + lm("t1"),
                 20: once(A.trace_str("loadClip a3 from enterFrame") + lc("X", "a3")), 27: chain + A.trace_str("loadClip a4") + lc("X", "a4"),
                 35: once(A.trace_str("loadMovie t2 from enterFrame") + lm("t2"))}, 42)


def loads_first():
    return when({1: b"".join(empty(("_root",), x, 20 + i) for i, x in enumerate(("t1", "a2", "a3"))) + A.trace_str("loadMovie t1") + lm("t1"),
                 2: A.trace_str("loadClip a2") + lc("X", "a2"), 3: A.trace_str("loadClip a3") + lc("X", "a3")}, 12)


# ------------------------------------------------------------------ hit tests
AT, TO = (40, 40), (140, 40)      # a square of 20 px stands at AT, goes to TO


def hit(c, *a):
    return call(c, "hitTest", *a, discard=False)


def tester():
    """t(label, clip): every form of hitTest at the middle of the old and of the new place."""
    c, s = var("c"), []
    for x, y in ((50, 50), (150, 50)):
        s += [" | %d:" % x, " ", hit(c, x, y), " ", hit(c, x, y, False), " ", hit(c, x, y, True)]
    for p in ("po", "pn"):
        s += [" | %s " % p, hit(c, R(p)), " ", hit(R(p), c)]
    b = set_var("bb", call(c, "getBounds", ROOTV, discard=False))
    b += trace_expr(var("l"), ": _x ", c + push("_x") + A.GET_MEMBER, " box ", *sum(([path("bb", k), " "] for k in ("xMin", "yMin", "xMax")), []), *s)
    return set_member(ROOTV, "t", fn(b, ("l", "c")))


def hit_moves():
    a, b = dict(tx=AT[0], ty=AT[1]), dict(tx=TO[0], ty=TO[1])
    # 1 square, 2 clip of it, 3 holder with "k", 4 clip whose frame 2 moves "k", 5 clip whose frame 2 moves its bare shape
    lib = (A.define_shape_rect(1, 20, 20) + A.define_sprite(2, [place(1, 1)]) + A.define_sprite(3, [place(1, 2, "k")])
           + A.define_sprite(4, [place(1, 2, "k") + A.do_action(A.STOP), place(1, move=True, tx=100) + A.do_action(A.STOP)])
           + A.define_sprite(5, [place(1, 1) + A.do_action(A.STOP), place(1, move=True, tx=100) + A.do_action(A.STOP)])
           + A.define_shape_rect(6, 60, 60) + A.define_sprite(7, [place(1, 6)]) + export(2, "sq") + export(3, "holder")
           + A.define_sprite(8, [place(1, 2, "k"), place(1, move=True, tx=100) + A.do_action(callf("t", "  its own frame script", path("this", "k")) + A.STOP)]))
    first = place(1, 2, "po", tx=45, ty=45, a=.3, d=.3) + place(2, 2, "pn", tx=145, ty=45, a=.3, d=.3)
    c30, s30 = 0.0, 1.0
    T = lambda label, c: callf("t", label, c)
    steps = []                                        # (tags, code), each followed by a frame that asks again

    def case(label, clips, tags=b"", before=b"", cid=2, depth=None, name=None, setup=None, **start):
        nonlocal first, code0
        d = 10 + len(steps)
        n = "m%d" % d
        if setup is None:
            first += place(d, cid, n, **(start or a))
        else:
            code0 += setup(n, d)
        ask = lambda w: b"".join(T(label + w + (" ." + ".".join(p) if p else ""), R(n, *p)) for p in clips)
        steps.append((tags(d) if callable(tags) else tags, A.trace_str("== " + label) + (before(n) if callable(before) else before) + ask(""), ask(", next frame")))
    code0 = b""
    mv = lambda **m: (lambda d: place(d, move=True, **m))
    case("moved by a tag", [()], mv(**b))
    case("moved by a tag twice", [()], mv(tx=240, ty=40))
    case("its parent moved by a tag", [(), ("k",)], mv(**b), cid=3)
    case("turned by a tag", [()], mv(a=0, b=1, c=-1, d=0, tx=160, ty=40), tx=40, ty=40)
    case("scaled by a tag", [()], mv(a=6, d=1, **a))
    case("moved by a tag, then by a script to 240", [()], mv(**b), lambda n: put(R(n), _x=240))
    case("moved by a script", [()], b"", lambda n: put(R(n), _x=140))
    case("its parent moved by a script", [(), ("k",)], b"", lambda n: put(R(n), _x=140), cid=3)
    case("its parent moved by a tag, itself by a script to 240", [(), ("k",)], mv(**b), lambda n: put(R(n, "k"), _x=100), cid=3)
    case("a clip attached in a clip moved by a tag", [("z",)], mv(**b), b"", cid=3)
    code0 += attach(("_root", "m%d" % (10 + len(steps) - 1)), "sq", "z", 5)
    case("invisible, moved by a tag", [()], mv(**b))
    code0 += put(R("m%d" % (10 + len(steps) - 1)), _visible=False)
    case("goto of its parent moves it", [(), ("k",)], b"", lambda n: call(R(n), "gotoAndStop", 2), cid=4)
    case("goto of the clip moves its shape", [()], b"", lambda n: call(R(n), "gotoAndStop", 2), cid=5)
    case("its parent plays to the frame that moves it", [("k",)], b"", b"", cid=4)
    prev = steps.pop()
    n = "m%d" % (10 + len(steps))
    first_play = call(R(n), "play")
    steps.append((b"", A.trace_str("== its parent plays on") + first_play + T("asked at once", R(n, "k")), T("next frame, the parent has moved it", R(n, "k")) + T("the parent", R(n))))
    case("placed in this frame", [()], lambda d: place(d, 2, "m%d" % d, **b), setup=lambda n, d: b"")
    case("another character by a tag", [()], lambda d: place(d, 7, move=True, tx=120, ty=20))
    case("attached and moved in this frame", [()], b"", lambda n: attach(("_root",), "sq", n, 200) + put(R(n), _x=40, _y=40) + T("before the move", R(n)) + put(R(n), _x=140), setup=lambda n, d: b"")
    case("attached earlier, asked, moved by a script", [()], b"", lambda n: T("before the move", R(n)) + put(R(n), _x=140), setup=lambda n, d: attach(("_root",), "sq", n, 200 + d) + put(R(n), _x=40, _y=40))
    # the root's own bare shape: a hole in no clip, asked through _root
    d = 10 + len(steps)
    first += place(d, 1, tx=40, ty=240)
    q = lambda w: trace_expr("root shape%s: " % w, hit(ROOTV, 50, 250, True), " ", hit(ROOTV, 150, 250, True))
    steps.append((place(d, move=True, tx=140, ty=240), A.trace_str("== a bare shape of the root moved by a tag") + q(""), q(", next frame")))
    q2 = lambda w: trace_expr("root%s: " % w, hit(ROOTV, 50, 290, True), " ", hit(ROOTV, 150, 290, True))
    d += 1
    first += place(d, 2, "low", tx=40, ty=280)
    steps.append((place(d, move=True, tx=140, ty=280), A.trace_str("== _root asked, its clip moved by a tag") + q2(""), q2(", next frame")))
    # a goto of the root itself, last: the target frame moves "g"
    d += 1
    first += place(d, 2, "g", **a) + place(d + 1, 8, "own", tx=40, ty=40)
    code0 += call(R("own"), "stop")
    frames = [first + A.do_action(tester() + code0), A.do_action(b"")]
    for tags, now, later in steps:
        frames += [tags + A.do_action(now), A.do_action(later), b""]
    frames += [A.do_action(A.trace_str("== a clip whose own script asks") + call(R("own"), "play")), b"", b""]
    n = len(frames)
    frames += [A.do_action(A.trace_str("== the root goes on two frames") + call(ROOTV, "gotoAndStop", n + 3) + T("at once", R("g")) + set_member(ROOTV, "onEnterFrame", fn(T("root enterFrame", R("g")) + call(ROOTV, "gotoAndPlay", n + 4) + set_member(ROOTV, "onEnterFrame", UNDEF)))),
               b"", place(d, move=True, **b) + A.do_action(T("script of the target", R("g"))), b"", A.do_action(A.trace_str("done") + A.STOP)]
    return lib, frames, len(frames) + 2


def hit_events():
    """Clip c goes 40 -> 140 in frame 6 and -> 240 in frame 9. Asked from every kind of script, each tick."""
    q = lambda w: callf("q", w)
    lib = (A.define_shape_rect(1, 20, 20) + A.define_sprite(2, [place(1, 1)]) + export(2, "sq")
           + A.define_sprite(3, [A.do_action(q("  frame script of a clip, 1")), A.do_action(q("  frame script of a clip, 2"))])
           + A.define_sprite(4, [b""]))
    body = trace_expr(var("w"), ": _x ", R("c", "_x"), *sum(([" ", hit(R("c"), x, 50, True)] for x in (50, 150, 250)), []),
                      " |", *sum(([" ", hit(R("c"), x, 50, False)] for x in (50, 150, 250)), []))
    f = [b""] * 13
    f[0] = (place(1, 4, "old", events=[(A.EV_ENTER_FRAME, q("  enterFrame of an older clip"))]) + place(5, 2, "c", tx=40, ty=40) + place(8, 3, "fs")
            + place(9, 4, "newer", events=[(A.EV_ENTER_FRAME, q("  enterFrame of a newer clip"))])
            + A.do_action(set_member(ROOTV, "q", fn(body, ("w",))) + set_member(ROOTV, "onEnterFrame", fn(q("  root enterFrame")))))
    f[5] = place(5, move=True, tx=140, ty=40)
    f[8] = place(5, move=True, tx=240, ty=40)
    for i in range(1, 13):
        f[i] += A.do_action(A.trace_str("f%d" % (i + 1)) + q("  root script") + (A.trace_str("done") + set_member(ROOTV, "onEnterFrame", UNDEF) + A.STOP if i == 12 else b""))
    return lib, f, 13


# ------------------------------------------------------------------ mouse
def button(bid, shape, label, menu=0, more=()):
    conds = [(1, "rollOver"), (2, "rollOut"), (4, "press"), (8, "release"), (0x10, "dragOut"), (0x20, "dragOver"), (0x40, "releaseOutside")] + list(more)
    acts = b""
    for i, (flag, w) in enumerate(conds):
        b = struct.pack("<H", flag) + trace_expr("  %s on(%s)" % (label, w)) + b"\0"
        acts += struct.pack("<H", 0 if i == len(conds) - 1 else 2 + len(b)) + b
    recs = bytes([0x0F]) + struct.pack("<HH", shape, 1) + b"\0\0" + b"\0"
    return A.tag(34, struct.pack("<HBH", bid, menu, 2 + len(recs)) + recs + acts)


CLIP_EVENTS = [(0x8, "mouseMove"), (0x10, "mouseDown"), (0x20, "mouseUp"), (0x400, "press"), (0x800, "release"), (0x1000, "releaseOutside"),
               (0x2000, "rollOver"), (0x4000, "rollOut"), (0x8000, "dragOver"), (0x10000, "dragOut")]
ROLLS = ("onRollOver", "onRollOut", "onPress", "onRelease", "onReleaseOutside", "onDragOver", "onDragOut")
MOVES = ("onMouseMove", "onMouseDown", "onMouseUp")


def steps_of(seq):
    out = [{"type": "Wait"}, {"type": "Wait"}]
    for kind, x, y in seq:
        e = {"type": {"m": "MouseMove", "d": "MouseDown", "u": "MouseUp"}[kind], "pos": [x, y]}
        if kind != "m":
            e["btn"] = "Left"
        out += [e, {"type": "Wait"}]
    return out


def pointer(seq):
    """The steps as an X server reports them: no move to where the pointer is, one before a click elsewhere."""
    at, out = None, []
    for e in seq:
        if e[0] == "m" and e[1:] == at:
            continue
        if e[0] in "du" and e[1:] != at:
            out.append(("m",) + e[1:])
        out.append(e)
        at = e[1:]
    return out


def mouse_order(listeners=True):
    lib = (A.define_shape_rect(1, 40, 40) + A.define_sprite(2, [place(1, 1)]) + export(2, "sq") + button(5, 1, "button") + A.define_sprite(6, [b""]))
    ev = lambda n, names: b"".join(set_member(R(n) if n != "_root" else ROOTV, e, fn(A.trace_str("  %s.%s" % (n, e)))) for e in names)
    clip = lambda n: [(f, A.trace_str("  %s onClipEvent(%s)" % (n, w))) for f, w in CLIP_EVENTS]
    tl = (place(1, 6, "low", events=clip("low")[:3]) + place(2, 2, "p", tx=100, ty=20, events=clip("p")) + place(3, 5, "bt", tx=140, ty=20)
          + place(4, 2, "q", tx=180, ty=20, events=clip("q")))
    s = b""
    if listeners:
        s = set_var("L1", new("Object")) + set_var("L2", new("Object"))
        s += call(var("Mouse"), "addListener", var("L1"))
    s += attach(("_root",), "sq", "a", 20) + put(R("a"), _x=20, _y=20) + attach(("_root",), "sq", "b", 21) + put(R("b"), _x=60, _y=20)
    if listeners:
        s += call(var("Mouse"), "addListener", var("L2"))
    for l in ("L1", "L2") if listeners else ():
        for e in MOVES:
            s += set_member(var(l), e, fn(trace_expr("  %s.%s " % (l, e), ROOTV + push("_xmouse") + A.GET_MEMBER, " ", ROOTV + push("_ymouse") + A.GET_MEMBER)))
    s += ev("a", MOVES + ROLLS) + ev("b", ROLLS + MOVES) + ev("_root", MOVES) + ev("bt", ROLLS)
    s += attach(("_root",), "sq", "z", 22) + put(R("z"), _x=20, _y=100) + ev("z", MOVES)      # no button handlers
    s += ev("p", MOVES[:1])
    seq = [("m", 5, 5), ("m", 40, 40), ("m", 42, 42), ("m", 80, 40), ("m", 120, 40), ("m", 160, 40), ("m", 200, 40), ("m", 240, 40), ("m", 40, 120), ("m", 40, 40),
           ("d", 40, 40), ("m", 5, 5), ("m", 40, 42), ("m", 80, 40), ("u", 80, 40), ("m", 82, 40), ("d", 82, 40), ("u", 82, 40), ("d", 82, 40), ("m", 120, 40), ("u", 120, 40),
           ("m", 122, 40), ("d", 122, 40), ("m", 160, 40), ("m", 122, 40), ("u", 122, 40), ("m", 160, 40), ("d", 160, 40), ("m", 200, 40), ("m", 160, 40), ("u", 160, 40),
           ("m", 200, 40), ("d", 200, 40), ("u", 200, 40), ("m", 240, 40), ("d", 240, 40), ("m", 40, 40), ("u", 40, 40)]
    f = [tl + A.do_action(s + A.trace_str("ready") + A.STOP)]
    return lib, f, 4 + len(seq), steps_of(seq)


PRESSED = CLIP_EVENTS[3:]


def say(n, evs=PRESSED):
    return [(f, A.trace_str("  %s onClipEvent(%s)" % (n, w))) for f, w in evs]


def methods(n, names=ROLLS):
    return b"".join(set_member(R(*n.split(".")), e, fn(A.trace_str("  %s.%s" % (n, e)))) for e in names)


def steps_said():
    """The root names each step before what it causes."""
    pos = lambda w: trace_expr(w + " ", ROOTV + push("_xmouse") + A.GET_MEMBER, " ", ROOTV + push("_ymouse") + A.GET_MEMBER)
    return b"".join(set_member(ROOTV, e, fn(pos(w))) for e, w in (("onMouseMove", "move"), ("onMouseDown", "down"), ("onMouseUp", "up")))


def across(y, xs, press=()):
    """Up over all xs; then for each x of press a press and a release there."""
    out = [("m", x, y) for x in xs] + [("m", 290, 290)]
    for x in press:
        out += [("m", x, y), ("d", x, y), ("u", x, y)]
    return out + [("m", 290, 290)]


def mouse_cover():
    """Pairs of 40 px squares that overlap by 20 px, the second one on top."""
    lib = (A.define_shape_rect(1, 40, 40) + A.define_sprite(2, [place(1, 1)]) + button(5, 1, "b1") + button(6, 1, "b2") + button(7, 1, "b3") + button(8, 1, "b4") + button(9, 1, "b5")
           + A.define_sprite(10, [place(1, 1) + place(2, 2, "in", tx=20, events=say("P1.in"))]) + A.define_sprite(11, [place(1, 1) + place(2, 9, "bi", tx=20)])
           + A.define_sprite(12, [place(1, 1) + place(2, 2, "in", tx=20)]))
    tl = place(1, 2, "p1", tx=20, ty=20, events=say("p1")) + place(2, 2, "p2", tx=40, ty=20, events=say("p2"))                    # clip events under clip events
    tl += place(3, 5, "b1", tx=100, ty=20) + place(4, 2, "p3", tx=120, ty=20, events=say("p3"))                                   # a button under clip events
    tl += place(5, 2, "p4", tx=180, ty=20, events=say("p4")) + place(6, 6, "b2", tx=200, ty=20)                                   # clip events under a button
    tl += place(7, 2, "m1", tx=20, ty=80) + place(8, 2, "p5", tx=40, ty=80, events=say("p5"))                                     # methods under clip events
    tl += place(9, 2, "p6", tx=100, ty=80, events=say("p6")) + place(10, 2, "m2", tx=120, ty=80)                                  # clip events under methods
    tl += place(11, 7, "b3", tx=180, ty=80) + place(12, 2, "k", tx=200, ty=80, events=[(0x8, b""), (0x2, b"")])                   # a button under a clip with mouseMove, enterFrame
    tl += place(13, 10, "P1", tx=20, ty=140, events=say("P1")) + place(14, 11, "P2", tx=100, ty=140, events=say("P2"))            # a clip with events, a button inside
    tl += place(15, 12, "P3", tx=180, ty=140, events=say("P3"))                                                                   # a clip with methods inside
    tl += place(16, 8, "b4", tx=20, ty=200) + place(17, 2, "o", tx=40, ty=200, events=say("o", [(0x4000, "rollOut")]))            # one event is enough?
    tl += place(18, 2, "p7", tx=100, ty=200, events=say("p7")) + place(19, 2, "p8", tx=120, ty=200, events=say("p8"))             # the upper one invisible
    s = steps_said() + methods("m1") + methods("m2") + methods("P3.in") + put(R("p8"), _visible=False)
    seq = []
    for y in (40, 100, 160):
        seq += across(y, (30, 50, 70, 110, 130, 150, 190, 210, 230), (50, 130, 210))
    seq += across(220, (30, 50, 70, 110, 130, 150), (50, 130))
    seq += [("m", 30, 40), ("d", 30, 40), ("m", 50, 40), ("m", 70, 40), ("m", 50, 40), ("u", 50, 40), ("m", 290, 290)]           # pressed below, dragged under the upper one
    seq = pointer(seq)
    return lib, [tl + A.do_action(s + A.trace_str("ready") + A.STOP)], 4 + len(seq), steps_of(seq)


def mouse_let_go():
    lib = A.define_shape_rect(1, 40, 40) + A.define_sprite(2, [place(1, 1)]) + button(5, 1, "bt")
    ev = lambda *w: [e for e in PRESSED if e[1] in w]
    away = lambda n, evs: [(f, b + (put(THIS, _y=240) if f == 0x400 else b"")) for f, b in say(n, evs)]
    tl = (place(1, 2, "p", tx=20, ty=20, events=say("p")) + place(2, 2, "q", tx=80, ty=20, events=say("q")) + place(3, 2, "r1", tx=140, ty=20, events=say("r1", ev("release")))
          + place(4, 2, "r2", tx=200, ty=20, events=say("r2", ev("releaseOutside"))) + place(5, 2, "a", tx=20, ty=80) + place(6, 5, "bt", tx=80, ty=80)
          + place(7, 2, "w", tx=140, ty=80, events=away("w", PRESSED)) + place(8, 2, "x", tx=200, ty=80, events=say("x")))
    s = steps_said() + methods("a") + methods("x")            # x has both
    P, Q, R1, R2, AA, B, W, X = (40, 40), (100, 40), (160, 40), (220, 40), (40, 100), (100, 100), (160, 100), (220, 100)
    O = (280, 160)
    seq = []

    def drag(*pts):
        nonlocal seq
        seq += [("m",) + pts[0], ("d",) + pts[0]] + [("m",) + t for t in pts[1:]] + [("u",) + pts[-1], ("m",) + O]
    for a in (P, R1, R2, X):
        drag(a)
        drag(a, O)
        drag(a, Q)
        drag(a, O, a)
    drag(P, AA)
    drag(P, B)
    drag(AA, P)
    drag(B, P)
    drag(O, P)
    drag(W)                                                   # its press handler takes it away from the mouse
    seq = pointer(seq)
    return lib, [tl + A.do_action(s + A.trace_str("ready") + A.STOP)], 4 + len(seq), steps_of(seq)


def mouse_menu():
    """Press on each, drag over all others, let go there."""
    more = [(0x80, "idle to down"), (0x100, "down to idle")]
    kinds = [("push", 0, ()), ("menu", 1, ()), ("pushmore", 0, more), ("menumore", 1, more), ("pushset", 0, more), ("menuunset", 1, more)]
    lib = A.define_shape_rect(1, 30, 30) + A.define_sprite(2, [place(1, 1)])
    tl = b""
    s = steps_said()
    for i, (n, menu, m) in enumerate(kinds):
        lib += button(10 + i, 1, n, menu, m)
        tl += place(1 + i, 10 + i, n, tx=10 + 45 * i, ty=20)
    s += methods("menu") + put(R("pushset"), trackAsMenu=True) + put(R("menuunset"), trackAsMenu=False)
    for i, n in enumerate(("c", "ctrue", "cfalse", "e", "etrue")):
        tl += place(20 + i, 2, n, tx=10 + 45 * i, ty=80, events=say(n) if n[0] == "e" else None)
        s += methods(n) if n[0] == "c" else b""
        s += put(R(n), trackAsMenu=n.endswith("true")) if len(n) > 1 else b""
    s += A.trace_str("trackAsMenu") + b"".join(trace_expr("  %s " % n, R(n, "trackAsMenu")) for n in ("push", "menu", "pushset", "menuunset", "c", "ctrue"))
    top = [(25 + 45 * i, 35) for i in range(6)]
    low = [(25 + 45 * i, 95) for i in range(5)]
    O = (285, 285)
    seq = []
    for a in (O, top[0], top[1], top[3], low[0], low[1], low[4]):
        for at in ((*top, O), (*low, O)):
            seq += [("m",) + a, ("d",) + a] + [("m",) + t for t in at if t != a] + [("u",) + O, ("m",) + O]
    for a, b in ((top[1], top[3]), (top[0], top[3]), (top[0], top[0]), (top[1], top[1]), (top[3], top[0]), (low[1], top[1]), (low[1], low[4]), (low[0], low[1]), (low[1], low[0]), (O, top[1]), (O, low[1])):
        seq += [("m",) + a, ("d",) + a] + ([("m",) + b] if a != b else []) + [("u",) + b, ("m",) + O]
    seq = pointer(seq)
    return lib, [tl + A.do_action(s + A.trace_str("ready") + A.STOP)], 4 + len(seq), steps_of(seq)


def mouse_carry():
    """h holds d. A press starts a drag of d, a release plays four frames, in which h or d is moved; the mouse rests meanwhile."""
    lib = (A.define_shape_rect(1, 60, 60) + A.define_shape_rect(3, 10, 10) + A.define_sprite(4, [place(1, 3)]) + A.define_sprite(2, [place(1, 3) + place(2, 4, "d", tx=5, ty=5)]) + A.define_sprite(5, [place(1, 1)]))
    d = R("h", "d")
    look = (set_var("pt", push(0, "Object") + b"\x40") + set_member(var("pt"), "x", 0) + set_member(var("pt"), "y", 0) + call(d, "localToGlobal", var("pt"))
            + trace_expr("  ", var("w"), " d ", R("h", "d", "_x"), " ", R("h", "d", "_y"), " on stage ", path("pt", "x"), " ", path("pt", "y"), " drop '", R("h", "d", "_droptarget"), "'"))
    lk = lambda w: callf("look", w)

    def when(n, k, body):
        return R(n) + push(k) + A.EQUALS2 + b"\x12" + A.if_(len(body)) + body
    s = set_member(ROOTV, "look", fn(look, ("w",))) + put(ROOTV, j=0, later=0)
    s += set_member(ROOTV, "onMouseMove", fn(trace_expr("move ", ROOTV + push("_xmouse") + A.GET_MEMBER, " ", ROOTV + push("_ymouse") + A.GET_MEMBER) + lk("in the handler") + set_member(ROOTV, "later", 1)))
    s += set_member(ROOTV, "onEnterFrame", fn(when("later", 1, set_member(ROOTV, "later", 0) + lk("a frame later"))))
    s += set_member(ROOTV, "onMouseDown", fn(set_member(ROOTV, "j", R("j") + push(1) + A.ADD2) + trace_expr("down ", R("j")) + when("j", 1, call(d, "startDrag", True)) + when("j", 2, call(d, "startDrag", False))
                                             + when("j", 3, call(d, "startDrag", True, 0, 0, 60, 60)) + when("j", 4, call(d, "startDrag", False)) + when("j", 5, call(d, "stopDrag")) + lk("in the handler")))
    s += set_member(ROOTV, "onMouseUp", fn(A.trace_str("up") + lk("in the handler") + call(ROOTV, "play")))
    acts = {2: "tag 100", 4: "tag 150", 6: "tag 60", 8: "tag 120", 10: "tag 20", 12: "script 180", 14: "self", 16: "turn", 17: "script 130", 18: "script 10"}
    f = [place(1, 5, "t", tx=150, ty=80) + place(2, 2, "h", tx=50, ty=50) + A.do_action(s + A.trace_str("ready") + A.STOP)]
    for i in range(2, 22):
        what, _, x = acts.get(i, "").partition(" ")
        tags = place(2, move=True, tx=int(x), ty=50) if what == "tag" else b""
        body = put(R("h"), _x=int(x)) if what == "script" else put(d, _x=70) if what == "self" else put(R("h"), _rotation=90) if what == "turn" else b""
        f.append(tags + A.do_action(trace_expr("f%d %s" % (i, acts.get(i, ""))) + lk("before") + body + lk("after") + (A.STOP if i % 4 == 1 else b"")))
    seq = []
    for a, b, c in (((100, 100), (110, 100), (112, 101)), ((120, 100), (125, 104), (160, 110)), ((165, 110), (170, 100), (120, 90)), ((120, 92), (130, 92), (170, 100)), ((100, 100), (104, 100), (106, 100))):
        seq += [("m",) + a, ("d",) + a, ("m",) + b, ("u",) + b, ("w",) * 3, ("m",) + c]
    out = [{"type": "Wait"}, {"type": "Wait"}]
    for e in seq:
        out += [{"type": "Wait"}] * 7 if e[0] == "w" else steps_of([e])[2:] + [{"type": "Wait"}]
    return lib, f, 3 + sum(e["type"] == "Wait" for e in out), out


def mouse_still(counted=True):
    """The mouse is pressed at (50, 50) and rests. Then tags and scripts move clips to it and away."""
    lib = (A.define_shape_rect(1, 20, 20) + A.define_sprite(2, [place(1, 1)]) + export(2, "sq") + A.define_shape_rect(3, 6, 6) + A.define_sprite(4, [place(1, 3)]))
    look = trace_expr("  drop '", R("drag", "_droptarget"), "' t hit ", hit(R("t"), 50, 50, True), " ", hit(R("t"), 50, 50, False),
                      " u hit ", hit(R("u"), 50, 50, True), " at ", R("drag", "_x"))
    s = b""
    for n in ("r", "s"):
        for e in ("onRollOver", "onRollOut"):
            s += set_member(R(n), e, fn(trace_expr("  %s.%s _x " % (n, e), R(n, "_x"))))
    each = set_member(ROOTV, "onEnterFrame", fn(A.trace_str("  enterFrame") + callf("look")))
    s += set_member(ROOTV, "look", fn(look)) + (each if counted else b"")
    s += set_member(ROOTV, "onMouseUp", fn(A.trace_str("up") + (b"" if counted else each) + call(ROOTV, "play")))
    f = [place(1, 2, "t", tx=40, ty=40) + place(2, 2, "u", tx=140, ty=40) + place(3, 2, "r", tx=140, ty=140) + place(4, 2, "s", tx=240, ty=140) + place(9, 4, "drag", tx=200, ty=200)
         + A.do_action(s + A.trace_str("ready") + A.STOP)]
    g = [b""] * 40
    g[2] = place(3, move=True, tx=40, ty=40)                            # r comes under the mouse, by a tag
    g[6] = place(3, move=True, tx=140, ty=140)
    g[10] = A.do_action(put(R("s"), _x=40, _y=40))                      # s, by a script
    g[14] = A.do_action(put(R("s"), _x=240, _y=140))
    g[18] = A.do_action(call(R("drag"), "startDrag", True) + A.trace_str("  startDrag"))
    g[22] = place(1, move=True, tx=140, ty=140)                         # t leaves by a tag
    g[26] = place(2, move=True, tx=40, ty=40)                           # u comes by a tag
    g[30] = A.do_action(put(R("u"), _x=140))                            # u leaves by a script
    g[34] = A.do_action(put(R("t"), _x=40, _y=40))                      # t comes by a script
    for i in range(40):
        f.append(g[i] + A.do_action(A.trace_str("f%d" % (i + 2)) + callf("look") + (A.trace_str("done") + set_member(ROOTV, "onEnterFrame", UNDEF) + A.STOP if i == 39 else b"")))
    steps = steps_of([("m", 50, 50), ("d", 50, 50), ("u", 50, 50)])
    return lib, f, 50, steps


def mouse_drag(listener=True):
    """drag follows the mouse from the press on. The third, fifth and seventh move over t shift it by a script."""
    lib = (A.define_shape_rect(1, 40, 40) + A.define_sprite(2, [place(1, 1)]) + A.define_shape_rect(3, 6, 6) + A.define_sprite(4, [place(1, 3)]))
    look = lambda w: trace_expr("  " + w + " at ", R("drag", "_x"), " ", R("drag", "_y"), " drop '", R("drag", "_droptarget"), "' t ", R("t", "_x"), " hit ",
                                hit(R("t"), ROOTV + push("_xmouse") + A.GET_MEMBER, ROOTV + push("_ymouse") + A.GET_MEMBER, True))
    s = set_var("L", new("Object")) + (call(var("Mouse"), "addListener", var("L")) if listener else b"") + set_var("n", 0)
    s += set_member(var("L"), "onMouseMove", fn(look("listener")))
    s += set_member(R("drag"), "onMouseMove", fn(set_member(ROOTV, "n", R("n") + push(1) + A.ADD2) + trace_expr("move ", R("n"), " to ", ROOTV + push("_xmouse") + A.GET_MEMBER) + look("drag") + call(ROOTV, "step" ) ))
    s += set_member(ROOTV, "onMouseMove", fn(look("root")))
    s += set_member(ROOTV, "onMouseDown", fn(A.trace_str("down") + call(R("drag"), "startDrag", True) + look("root")))
    s += set_member(ROOTV, "onMouseUp", fn(A.trace_str("up") + look("root") + call(R("drag"), "stopDrag")))
    s += set_member(R("r"), "onRollOver", fn(look("r.onRollOver"))) + set_member(R("r"), "onRollOut", fn(look("r.onRollOut")))

    def when_n(n, body):
        return R("n") + push(n) + A.EQUALS2 + b"\x12" + A.if_(len(body)) + body
    s += set_member(ROOTV, "step", fn(when_n(5, put(R("t"), _x=240) + look("t moved away")) + when_n(7, put(R("t"), _x=100) + look("t moved back"))))
    f = [place(1, 2, "t", tx=100, ty=20) + place(2, 2, "r", tx=20, ty=100) + place(9, 4, "drag", tx=200, ty=200) + A.do_action(s + A.trace_str("ready") + A.STOP)]
    seq = [("m", 30, 30), ("d", 30, 30), ("m", 32, 30), ("m", 110, 30), ("m", 112, 30), ("m", 114, 30), ("m", 116, 30), ("m", 118, 30), ("m", 120, 30), ("m", 180, 30), ("m", 40, 110),
           ("m", 42, 110), ("u", 42, 110), ("m", 110, 32), ("m", 40, 112)]
    return lib, f, 4 + len(seq), steps_of(seq)


# ------------------------------------------------------------------ bounds of nothing
def rect_of(label, c, to):
    return set_var("b", call(c, "getBounds", to, discard=False)) + trace_expr(label + " ", *sum(([path("b", k), " "] for k in ("xMin", "yMin", "xMax", "yMax")), []))


def empty_bounds():
    looks = [("scaled 200 50", dict(_xscale=200, _yscale=50)), ("turned 30", dict(_rotation=30)), ("turned 45", dict(_rotation=45)), ("turned 90", dict(_rotation=90)),
             ("turned -20, scaled 130 70", dict(_rotation=-20, _xscale=130, _yscale=70)), ("mirrored", dict(_xscale=-100)), ("scaled 33.3", dict(_xscale=33.3, _yscale=33.3)), ("half", dict(_xscale=50, _yscale=50)),
             ("turned 180", dict(_rotation=180)), ("turned 200, 80 60", dict(_rotation=200, _xscale=80, _yscale=60)), ("0 wide", dict(_xscale=0)), ("moved", dict())]
    s = empty(("_root",), "e", 1) + put(R("e"), _x=50, _y=50)
    for i, (label, kw) in enumerate(looks):
        n = "h%d" % i
        s += empty(("_root",), n, 10 + i) + put(R(n), _x=10.35, _y=20, **{k: float(v) if v != int(v) else int(v) for k, v in kw.items()}) + empty(("_root", n), "e", 1) + empty(("_root", n), "f", 2) + put(R(n, "f"), _x=-7, _y=3, _rotation=10)
        s += A.trace_str(label) + rect_of("  e in it", R("e"), R(n)) + rect_of("  its e in root", R(n, "e"), ROOTV) + rect_of("  itself in root", R(n), ROOTV)
        s += rect_of("  its f in root", R(n, "f"), ROOTV) + rect_of("  its f in it", R(n, "f"), R(n)) + rect_of("  it in its f", R(n), R(n, "f")) + rect_of("  its e in e", R(n, "e"), R("e")) + rect_of("  itself in itself", R(n), R(n))
        s += trace_expr("  size ", R(n, "_width"), " ", R(n, "_height"))
    return b"", [A.do_action(s), A.do_action(A.trace_str("done") + A.STOP)], 3


def main(out):
    def save(name, prefix, frames, ticks, steps=None, child=False, version=8):
        d = out / name
        d.mkdir(parents=True, exist_ok=True)
        A.swf_file(d / "test.swf", frames, w=300, h=300, prefix=prefix, version=version)
        if child:
            A.swf_file(d / "child.swf", CHILD, w=50, h=50, version=version)
        if steps:
            (d / "input.json").write_text(json.dumps(steps, indent=0) + "\n")
        (d / "test.toml").write_text("num_ticks = %d\n" % ticks)
        (d / "output.txt").touch()
    for name, build in (("w7_loads_clips", loads_clips), ("w7_loads_levels", loads_levels), ("w7_loads_when", loads_when), ("w7_loads_first", loads_first)):
        frames, ticks = build()
        save(name, b"", frames, ticks, child=True)
    for name, build in (("w7_hit_moves", hit_moves), ("w7_hit_events", hit_events), ("w7_mouse_order", mouse_order), ("w7_mouse_still", mouse_still), ("w7_mouse_drag", mouse_drag), ("w7_empty_bounds", empty_bounds),
                        ("w7_mouse_rolls", lambda: mouse_order(False)), ("w7_mouse_rest", lambda: mouse_still(False)), ("w7_mouse_pull", lambda: mouse_drag(False)),
                        ("w7_mouse_cover", mouse_cover), ("w7_mouse_let_go", mouse_let_go), ("w7_mouse_menu", mouse_menu), ("w7_mouse_carry", mouse_carry)):
        r = build()
        save(name, *r)


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
