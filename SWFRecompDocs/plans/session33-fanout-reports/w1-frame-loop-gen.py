#!/usr/bin/env python3
"""Benchmark movies for the per-frame clip walks.  gen_frame_loop.py <kind> <clips> <out.swf>

timeline     clips/2 named holders on the root, each with one child `kid`; every sprite has 2 frames and plays
timeline1    the same, but every sprite is unnamed (auto-named instanceN)
attach       clips from _root.attachMovie (2-frame symbol that plays)
attachstop   the same symbol with one frame (nothing to advance)
attachef     attach, plus an onEnterFrame that counts on each clip
place        `timeline`, but the root has 2 frames and replaces every holder on each (placement churn)
avm2         a display list of `clips` Sprites, each with an ENTER_FRAME listener
"""
import struct
import sys
from pathlib import Path
ROOT = next(up for up in Path(__file__).resolve().parents if (up / 'ruffle-tests').is_dir())
sys.path.insert(0, str(ROOT / 'ruffle-tests/tests/swfs/regression/_lib'))
import avm1asm as A

kind, n, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])


def cell(i):
    return (i % 80) * 100, (i // 80) * 100


if kind == 'avm2':
    from abcasm import Movie
    m = Movie()
    m.slot('n', 'int')
    f = m.method('tick', params=1)
    f.get(0).get(0).op('getproperty', 'n').op('increment_i').op('setproperty', 'n').op('returnvoid')
    c = m.iinit
    c.push(0).set(1)
    c.loop('top')
    c.op('findpropstrict', 'flash.display.Sprite').op('constructprop', 'flash.display.Sprite', 0).set(2)
    c.get(2).get(1).op('setproperty', 'x')
    c.get(0).get(2).op('callpropvoid', 'addChild', 1)
    c.get(2).push('enterFrame').get(0).op('getproperty', 'tick').op('callpropvoid', 'addEventListener', 2)
    c.get(1).op('increment_i').op('convert_i').set(1)
    c.get(1).push(n).op('iflt', 'top')
    m.save(out, frames=1)
    sys.exit()

shape = A.define_shape_rect(1, 4, 4)
put = A.place_object2(1, 1, tx=0, ty=0)
kid = A.define_sprite(2, [put, b''])
defs = shape + kid
if kind in ('timeline', 'timeline1', 'place'):
    named = kind != 'timeline1'
    defs += A.define_sprite(3, [A.place_object2(1, 2, name='kid' if named else None, tx=0, ty=0), b''])
    root = b''.join(A.place_object2(i + 1, 3, name=f'c{i}' if named else None, tx=cell(i)[0], ty=cell(i)[1])
                    for i in range(n // 2))
    if kind == 'place':
        gone = b''.join(A.remove_object2(i + 1) for i in range(n // 2))
        A.swf_file(out, [gone + root, gone + root], prefix=defs)
    else:
        A.swf_file(out, [root + A.do_action(A.STOP)], prefix=defs)
else:
    sym = A.define_sprite(4, [put] if kind == 'attachstop' else [put, b''])
    export = A.tag(56, struct.pack('<HH', 1, 4) + b'sym\0')
    code = A.set_var('i', 0)
    body = A.call_method(A.get_var('_root'), 'attachMovie', 'sym', A.concat('c', A.get_var('i')), A.get_var('i'), discard=False)
    body += A.store_register(1) + A.POP
    body += A.set_member(A.push_register(1), '_x', A.get_var('i'))
    if kind == 'attachef':
        inner = A.set_var('t', A.get_var('t') + A.push(1) + A.ADD2)
        fn = b'\0' + struct.pack('<HH', 0, len(inner))
        body += A.push_register(1) + A.push('onEnterFrame') + A._rec(0x9B, fn) + inner + A.SET_MEMBER
    body += A.set_var('i', A.get_var('i') + A.push(1) + A.ADD2)
    test = A.get_var('i') + A.push(n) + A._rec(0x48)          # Less2
    code += body + test
    code += A.if_(-(len(body + test) + 5))
    # one playing sprite on the root, or the player stops ticking when nothing plays (attachstop)
    alive = A.place_object2(1, 2, name='alive', tx=0, ty=0)
    A.swf_file(out, [alive + A.do_action(A.set_var('t', 0) + code + A.STOP)], prefix=defs + sym + export)
