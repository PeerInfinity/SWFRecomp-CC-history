#!/usr/bin/env python3
"""Benchmark movies of w1-gpu-uploads. Usage: make_movies.py OUT_DIR [REPO_ROOT]

Writes OUT_DIR/<name>/{test.swf,test.toml,output.txt}: a test directory that verify_output.py can
build, and a SWF that any player can run (the movies go on for ever, at 60 fps).

shapes_NxK    N clips drawn with the drawing API (12-gon, 1 px outline), K of them move each frame
redraw_1000xK 1,000 such clips, K of them are cleared and drawn again each frame, a little different
shapes_toggle 1,000 such clips, and the FIRST one is shown and hidden in turn (all later slots shift)
text_200x1    200 text fields, one gets new text each frame
blur_20xK     20 clips with a BlurFilter, K of them move
cache_20xK    20 clips with cacheAsBitmap, K of them move
bitmaps_NxK   AVM2: N Bitmap objects on 10 BitmapData (32 x 32), K of them move
as3shapes_NxK AVM2: N Shape objects (rectangle and circle), K of them move
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE.parents[3]
sys.path.insert(0, str(ROOT / 'ruffle-tests/tests/swfs/regression/_lib'))
from avm1asm import (STOP, Bits, tag, EV_ENTER_FRAME, ADD2, GET_MEMBER, GET_VARIABLE, SET_VARIABLE, SET_MEMBER, _rec, call_method,  # noqa: E402
                     define_sprite, do_action, get_path, get_var, if_, jump, place_object2, push, set_member,
                     set_var, swf_file)
from abcasm import Movie  # noqa: E402
import math  # noqa: E402

W, H = 800, 600
MUL, DIV, MOD, LESS2, NOT = _rec(0x0C), _rec(0x0D), _rec(0x3F), _rec(0x48), _rec(0x12)
NEW_OBJECT, INIT_ARRAY, INT = _rec(0x40), _rec(0x42), _rec(0x18)


def for_(var, n, body):
    """for (var = 0; var < n; var++) body"""
    body += set_var(var, get_var(var) + push(1) + ADD2)
    test = get_var(var) + push(n) + LESS2 + NOT
    loop = test + if_(len(body) + 5) + body
    return set_var(var, 0) + loop + jump(-(len(loop) + 5))


def arith(a, op, b):
    x = [v if isinstance(v, bytes) else push(v) for v in (a, b)]
    return x[0] + x[1] + op


def write(out, name, **kw):
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    (d / 'test.toml').write_text('num_frames = 16\n\n[image_comparisons.output]\ntolerance = 0\nmax_outliers = 0\n')
    (d / 'output.txt').write_text('')
    return d / 'test.swf'


def avm1(out, name, setup, frame, defs=b''):
    ctl = define_sprite(1, [b'']) + defs
    f1 = do_action(set_var('n', 0) + setup)
    f1 += place_object2(1, 1, 'ctl', 0, 0,
                        clip_actions=[(EV_ENTER_FRAME, set_var('_root.n', get_var('_root.n') + push(1) + ADD2) + frame)])
    swf_file(write(out, name), [f1] + [b''] * 40 + [do_action(STOP)], version=8, frame_rate=60, w=W, h=H, prefix=ctl)


def draw(c, radius, color, turn=b''):
    """A filled 12-gon with a 1 px outline. turn: code that gives the first point's x offset."""
    pts = [(radius * math.cos(k * math.pi / 6), radius * math.sin(k * math.pi / 6)) for k in range(13)]
    x0 = arith(float(pts[0][0]), ADD2, turn) if turn else float(pts[0][0])
    code = call_method(c, 'lineStyle', 1, 0x203040, 100) + call_method(c, 'beginFill', color, 100)
    code += call_method(c, 'moveTo', x0, float(pts[0][1]))
    for x, y in pts[1:-1]:
        code += call_method(c, 'lineTo', round(x, 3) + 0.0, round(y, 3) + 0.0)
    return code + call_method(c, 'lineTo', x0, float(pts[0][1])) + call_method(c, 'endFill')


def clips(count, cols, step, radius, extra=b''):
    """count clips c0.., each a filled 12-gon with an outline."""
    i = get_var('i')
    nm = push('c') + i + ADD2
    c = get_var('c')
    body = call_method(get_var('_root'), 'createEmptyMovieClip', nm, i + push(10) + ADD2)
    body += set_var('c', get_var('_root') + nm + GET_MEMBER)
    body += set_member(c, 'bx', arith(arith(arith(i, MOD, cols), MUL, step), ADD2, step // 2 + 4))
    body += set_member(c, '_x', get_path('c', 'bx'))
    body += set_member(c, '_y', arith(arith(arith(i, DIV, cols) + INT, MUL, step), ADD2, step // 2 + 4))
    body += draw(c, radius, arith(arith(i, MUL, 7919), MOD, 0xFFFFFF)) + extra
    return for_('i', count, body)


def move(count, total):
    """c[k * total / count]._x = bx + n % 8"""
    if count == 0:
        return b''
    nm = push('c') + arith(get_var('k'), MUL, total // count) + ADD2
    body = set_var('c', get_var('_root') + nm + GET_MEMBER)
    body += set_member(get_var('c'), '_x', arith(get_path('c', 'bx'), ADD2, arith(get_var('_root.n'), MOD, 8)))
    return for_('k', count, body)


def redraw(count, total):
    """c[k * total / count] is cleared and drawn again, one point moved by n % 4 px."""
    nm = push('c') + arith(get_var('k'), MUL, total // count) + ADD2
    c = get_var('c')
    body = set_var('c', get_var('_root') + nm + GET_MEMBER) + call_method(c, 'clear')
    return for_('k', count, body + draw(c, 8, 0x4060C0, arith(get_var('_root.n'), MOD, 4)))


def font(char_id, name, text):
    """DefineFont2 with layout: one ring-like glyph of 16 edges per character of `text`, plus the space."""
    codes = sorted(set(text) | {' '})
    shapes = []
    for ch in codes:
        b = Bits().u(1, 4).u(0, 4)
        if ch != ' ':
            r = 200 + 7 * (ord(ch) % 20)
            pts = [(300 + (r if k % 2 else r - 90) * math.cos(k * math.pi / 8),
                    -330 + (r if k % 2 else r - 90) * math.sin(k * math.pi / 8)) for k in range(16)]
            pts = [(round(x), round(y)) for x, y in pts]
            pts.append(pts[0])
            b.u(0, 1).u(0, 1).u(0, 1).u(0, 1).u(1, 1).u(1, 1).u(12, 5).s(pts[0][0], 12).s(pts[0][1], 12).u(1, 1)
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                b.u(1, 1).u(1, 1).u(10, 4).u(1, 1).s(x1 - x0, 12).s(y1 - y0, 12)
        b.u(0, 6)
        shapes.append(b.bytes())
    n = len(codes)
    offsets, at = b'', 2 * n + 2
    for sh in shapes:
        offsets += struct.pack('<H', at)
        at += len(sh)
    body = struct.pack('<HBBB', char_id, 0x80 | 0x04, 1, len(name)) + name.encode() + struct.pack('<H', n)
    body += offsets + struct.pack('<H', at) + b''.join(shapes)
    body += b''.join(struct.pack('<H', ord(c)) for c in codes) + struct.pack('<HHh', 900, 200, 0)
    body += struct.pack('<h', 620) * n + (Bits().u(0, 5).bytes()) * n + struct.pack('<H', 0)
    return tag(48, body) + tag(56, struct.pack('<HH', 1, char_id) + name.encode() + b'\0')


def new_blur():
    return push(1, 6, 6, 3) + get_path('flash', 'filters') + push('BlurFilter') + _rec(0x53)


def as3(out, name, build, count, moving):
    """build(c, i): pushes nothing, leaves display object number i in local 5."""
    m = Movie(version=15)
    m.slot('list')
    m.slot('n')
    c = m.iinit
    c.get(0).op('newarray', 0).op('initproperty', 'list')
    c.get(0).push(0).op('initproperty', 'n')
    build(m, c)
    c.push(0).op('convert_i').set(4).op('jump', 'test').loop('loop')
    build(m, c, True)
    # x = (i % 40) * 19 + 4, y = int(i / 40) * 19 + 4: kept in locals 6 and 7
    c.get(5).get(6).op('setproperty', 'x').get(5).get(7).op('setproperty', 'y')
    c.get(0).get(5).op('callpropvoid', 'addChild', 1)
    c.get(0).op('getproperty', 'list').get(5).op('callpropvoid', 'AS3:push', 1)
    c.get(6).push(19).op('add').op('convert_i').set(6)
    c.get(6).push(760).op('iflt', 'same').push(4).op('convert_i').set(6)
    c.get(7).push(19).op('add').op('convert_i').set(7)
    c.at('same').get(4).op('increment_i').op('convert_i').set(4)
    c.at('test').get(4).push(count).op('iflt', 'loop')
    e = m.method('onEnter', params=1)               # this.n toggles 0..7, x += 1 or x -= 7
    e.get(0).get(0).op('getproperty', 'n').push(1).op('add').op('convert_i').op('setproperty', 'n')
    e.push(1).op('convert_i').set(4)
    e.get(0).op('getproperty', 'n').push(8).op('iflt', 'go')
    e.get(0).push(0).op('setproperty', 'n').push(-7).op('convert_i').set(4)
    e.at('go').push(0).op('convert_i').set(2).op('jump', 'test').loop('loop')
    e.get(0).op('getproperty', 'list').get(2).op('getproperty', None).op('coerce_a').set(3)
    e.get(3).get(3).op('getproperty', 'x').get(4).op('add').op('setproperty', 'x')
    e.get(2).push(max(count // moving, 1) if moving else 1).op('add').op('convert_i').set(2)
    e.at('test').get(2).push(count if moving else 0).op('iflt', 'loop')
    e.op('returnvoid')
    c.get(0).push('enterFrame').get(0).op('getproperty', 'onEnter').op('callpropvoid', 'addEventListener', 2)
    m.save(write(out, name), rate=60, w=W, h=H)


def build_bitmaps(m, c, item=False):
    if not item:
        m.slot('data')
        c.push(4).op('convert_i').set(6).push(4).op('convert_i').set(7)
        c.get(0)
        for i in range(10):
            c.op('findpropstrict', 'flash.display.BitmapData').push(32).push(32).push(False)
            c.push(0x3377AA + i * 0x140A05).op('constructprop', 'flash.display.BitmapData', 4)
        c.op('newarray', 10).op('initproperty', 'data')
        for i in range(10):                         # a mark inside, so that a wrong texture shows
            c.get(0).op('getproperty', 'data').push(i).op('getproperty', None)
            c.op('findpropstrict', 'flash.geom.Rectangle').push(i).push(3).push(9).push(9)
            c.op('constructprop', 'flash.geom.Rectangle', 4).push(0xFFFFFF - i * 0x110000)
            c.op('callpropvoid', 'fillRect', 2)
        c.push(0).op('convert_i').set(8)
        return
    c.op('findpropstrict', 'flash.display.Bitmap').get(0).op('getproperty', 'data').get(8).op('getproperty', None)
    c.op('constructprop', 'flash.display.Bitmap', 1).op('coerce_a').set(5)
    c.get(8).op('increment_i').op('convert_i').set(8)
    c.get(8).push(10).op('iflt', 'wrap').push(0).op('convert_i').set(8).at('wrap')


def build_shapes(m, c, item=False):
    if not item:
        c.push(4).op('convert_i').set(6).push(4).op('convert_i').set(7)
        return
    c.op('findpropstrict', 'flash.display.Shape').op('constructprop', 'flash.display.Shape', 0).op('coerce_a').set(5)
    g = c.get(5).op('getproperty', 'graphics').op('coerce_a').set(9)
    g.get(9).get(4).push(7919).op('multiply').op('convert_i').op('callpropvoid', 'beginFill', 1)
    g.get(9).push(0).push(0).push(12).push(12).op('callpropvoid', 'drawRect', 4)
    g.get(9).push(0xFFFFFF).op('callpropvoid', 'beginFill', 1)
    g.get(9).push(6).push(6).push(4).op('callpropvoid', 'drawCircle', 3)
    g.get(9).op('callpropvoid', 'endFill', 0)


def main():
    out = Path(sys.argv[1]).resolve()
    for n in (250, 1000):
        for k in (0, 1, 100):
            avm1(out, f'shapes_{n}x{k}', clips(n, 40, 19, 8), move(k, n))
    for k in (1, 100):
        avm1(out, f'redraw_1000x{k}', clips(1000, 40, 19, 8), redraw(k, 1000))
    toggle = set_member(get_path('_root', 'c0'), '_visible', arith(get_var('_root.n'), MOD, 2))
    avm1(out, 'shapes_toggle', clips(1000, 40, 19, 8), toggle)
    i = get_var('i')
    nm = push('t') + i + ADD2
    field = call_method(get_var('_root'), 'createTextField', nm, i + push(10) + ADD2,
                        arith(arith(arith(i, MOD, 10), MUL, 79), ADD2, 4),
                        arith(arith(arith(i, DIV, 10) + INT, MUL, 29), ADD2, 4), 76, 26)
    f = get_var('_root') + nm + GET_MEMBER
    field += set_member(f, 'embedFonts', True)
    field += call_method(f, 'setNewTextFormat', push(12, 'Bench', 2, 'TextFormat') + NEW_OBJECT)
    field += set_member(f, 'text', push('Field ') + i + ADD2)
    avm1(out, 'text_200x1', for_('i', 200, field),
         set_member(get_path('_root', 't50'), 'text', push('Count ') + get_var('_root.n') + ADD2),
         font(2, 'Bench', 'Field Count 0123456789'))
    for k in (0, 20):
        blur = set_member(get_var('c'), 'filters', new_blur() + push(1) + INIT_ARRAY)
        avm1(out, f'blur_20x{k}', clips(20, 5, 100, 40, blur), move(k, 20))
        avm1(out, f'cache_20x{k}', clips(20, 5, 100, 40, set_member(get_var('c'), 'cacheAsBitmap', True)), move(k, 20))
    as3(out, 'bitmaps_300x300', build_bitmaps, 300, 300)
    as3(out, 'bitmaps_300x0', build_bitmaps, 300, 0)
    as3(out, 'as3shapes_1000x1', build_shapes, 1000, 1)


main()
