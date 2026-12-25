#!/usr/bin/env python3
"""avm1_loaded_movie_spawn_deep: copies and attached clips made by a clip's own timeline,
in a movie that was never loaded (p), in the root of a loaded movie (t, h) and in a clip
of the loaded movie (t.in, h.in).

Every place runs the same script on its first frame:
  src  a placed two-frame clip with clip events (load, enterFrame, unload), a drawing, a
       scale and an alpha of its own
  c1   src by the CloneSprite opcode       c2   src by the method
  c3   a copy of the copy c2               a1   attachMovie       a2  a copy of a1
  e1   createEmptyMovieClip + a drawing    e2   a copy of e1
and on its fourth frame:
  c1 goes by the RemoveSprite opcode, c2 by the method, a1 by an attachMovie at its depth,
  e1 by a copy at its depth; the places have clips of the same names, and only the ones of
  the running clip may go.
Each picture row (one per place) shows which copies draw, where, and with whose drawing.

Usage: create_test_swf.py [outdir]   (default: beside this file)
"""
import os
import struct
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
for up in Path(HERE).parents:   # beside regression/_lib, or in the repo's docs
    for lib in (up / '_lib', up / 'ruffle-tests/tests/swfs/regression/_lib'):
        if lib.is_dir():
            sys.path.insert(0, str(lib))
from avm1asm import *  # noqa

OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
CLONE, REMOVE, IF, GET, SETMEM, ADD2 = b'\x24', b'\x25', b'\x9d\x02\x00', GET_VARIABLE, SET_MEMBER, b'\x47'


def get(path):
    return get_path(*path.split('.'))


def callm(target, method, *args):
    return call_method(get(target), method, *[push(a) for a in args])


def trace_concat(*parts):
    return concat(*parts) + TRACE


def this(label):
    return push('this') + GET + push(label) + ADD2 + TRACE


def once(label):
    """trace(this + label) the first time only."""
    body = this(label) + push('this') + GET + push('seen', True) + SETMEM
    return get('this.seen') + IF + struct.pack('<h', len(body)) + body


def place_ev(depth, cid, name, x, y, events=None):
    return place_object2(depth, cid, name, x * 20, y * 20, clip_actions=events)


def setp(n, **kw):
    return b''.join(get(n) + push(k, v) + SETMEM for k, v in kw.items())


def draw(n, rgb, x, y, w):
    c = callm(n, 'beginFill', rgb, 100) + callm(n, 'moveTo', x, y)
    for px, py in ((x + w, y), (x + w, y + w), (x, y + w), (x, y)):
        c += callm(n, 'lineTo', px, py)
    return c + callm(n, 'endFill')


NAMES = ('src', 'c1', 'c2', 'c3', 'a1', 'a2', 'a3', 'e1', 'e2', 'e3')


def report(names):
    return b''.join(trace_concat(n + ' ', get('this.' + n), ' x', get('this.%s._x' % n), ' s', get('this.%s._xscale' % n),
                                 ' v ', get('this.%s.v' % n), ' f', get('this.%s._currentframe' % n)) for n in names)


def make():
    return (this(' make') + setp('src', _xscale=150, _alpha=50, v='kept') + draw('src', 0x0000ff, 0, 10, 4)
            + push('src', 'c1', 16384 + 11) + CLONE + setp('c1', _x=30)
            + callm('src', 'duplicateMovieClip', 'c2', 12) + setp('c2', _x=50)
            + callm('c2', 'duplicateMovieClip', 'c3', 13) + setp('c3', _x=70)
            + callm('this', 'attachMovie', 'sym', 'a1', 14) + setp('a1', _x=90) + draw('a1', 0x00a000, 0, 10, 4)
            + callm('a1', 'duplicateMovieClip', 'a2', 15) + setp('a2', _x=110)
            + callm('this', 'createEmptyMovieClip', 'e1', 16) + setp('e1', _x=130) + draw('e1', 0xc000c0, 0, 0, 10)
            + callm('e1', 'duplicateMovieClip', 'e2', 17) + setp('e2', _x=150)
            + report(NAMES[:6] + NAMES[7:9]))


def change():
    return (this(' change') + push('c1') + REMOVE + callm('c2', 'removeMovieClip')
            + callm('this', 'attachMovie', 'sym', 'a3', 14) + setp('a3', _x=170)
            + callm('e2', 'duplicateMovieClip', 'e3', 16) + setp('e3', _x=190)
            + report(NAMES))


SRC = place_ev(2, 2, 'src', 10, 4, [(0x01, this(' load')), (0x02, once(' enterFrame')), (0x04, this(' unload'))])
DEFS = (define_shape_rect(1, 10, 10, (200, 0, 0)) + define_sprite(2, [place_ev(1, 1, 'q', 0, 0) + do_action(this(' s1')), do_action(this(' s2') + STOP)])
        + tag(56, struct.pack('<HH', 1, 2) + b'sym\0') + define_sprite(6, [SRC + do_action(make()), b'', b'', do_action(change()), b'', do_action(report(NAMES) + STOP)]))
CHILD = dict(prefix=DEFS, h=40, frames=[SRC + place_ev(1, 6, 'in', 0, 20) + do_action(make()), b'', b'', do_action(change()), b'', do_action(report(NAMES) + STOP)])
MAIN = dict(prefix=DEFS + define_sprite(7, [b'']), h=100, frames=[
    place_ev(1, 6, 'p', 0, 0) + place_ev(2, 7, 't', 0, 20) + do_action(callm('_root', 'createEmptyMovieClip', 'h', 5) + setp('h', _y=60)),
    b'', b'', b'', b'', b'', b'',
    do_action(push('load t') + TRACE + callm('t', 'loadMovie', 'child.swf')), b'', b'', b'', b'', b'', b'', b'', b'',
    do_action(push('load h') + TRACE + callm('h', 'loadMovie', 'child.swf')), b'', b'', b'', b'', b'', b'', b'', b'',
    do_action(push('end') + TRACE + STOP)])

swf_file(Path(OUT) / 'test.swf', w=210, **MAIN)
swf_file(Path(OUT) / 'child.swf', w=210, **CHILD)
