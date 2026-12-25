#!/usr/bin/env python3
"""Benchmark movies for the per-frame clip walks.  gen_frame_loop.py <kind> <clips> <out.swf>

timeline     clips/2 named holders on the root, each with one child `kid`; every sprite has 2 frames and plays
timeline1    the same, but every sprite is unnamed (auto-named instanceN)
attach       clips from _root.attachMovie (2-frame symbol that plays)
attachstop   the same symbol with one frame (nothing to advance)
attachef     attach, plus an onEnterFrame that counts on each clip
place        `timeline`, but the root has 2 frames and replaces every holder on each (placement churn)
spawn        `attach` without the scripts on the clips: read the cost of the tick that attaches them all
dup          the same with duplicateMovieClip
empty        the same with createEmptyMovieClip
respawn      the root has 2 frames and attaches every clip again, at the same depths, on each
churn        the root has 2 frames; each removes every clip and attaches it again
clones       duplicateMovieClip once, then a root whose second frame plays from the first (the goto back looks at every clone)
swap         the clips of `spawn`; in every frame each clip calls swapDepths(<depth of its mirror image>)
swapclip     the same, but swapDepths(<the mirror clip>)
move         in every frame each clip moves to a free depth (one frame up by 10,000, the next one back)
rename       in every frame each clip gets another _name (c<i>, then d<i>, and back)
props        an object: in every frame, set c0..c<n-1>, then delete them in the same order
propsrev     the same, deleted from the last to the first
propsqueue   an object that keeps n members: in every frame, delete the oldest n one by one and add a new one after each
propsenum    an object of n members; in every frame, delete every second one, for..in, and add them again
avm2props    `props` in AS3 (a plain Object)
avm2queue    `propsqueue` in AS3
avm2keep     an AS3 Object of n members; every frame reads and writes each one (no delete)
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

if kind in ('avm2props', 'avm2queue', 'avm2keep'):
    import abcasm
    abcasm.MN_OPS['deleteproperty'] = 0x6A
    m = abcasm.Movie()
    m.slot('o', 'Object')
    m.slot('t', 'int')

    def name(c, base=None):                              # leaves 'c' + (i + base)
        c.push('c').get(2)
        if base is not None:
            c.get(base).op('add')
        c.op('add').op('coerce_s')

    def each(c, label, body):
        c.push(0).set(2)
        c.loop(label)
        body()
        c.get(2).op('increment_i').op('convert_i').set(2)
        c.get(2).push(n).op('iflt', label)

    def put(c, base=None):
        c.get(3)
        name(c, base)
        c.get(2).op('setproperty', None)

    def drop(c, base=None):
        c.get(3)
        name(c, base)
        c.op('deleteproperty', None).op('pop')
    f = m.method('tick', params=1)
    f.get(0).op('getproperty', 'o').set(3)
    if kind == 'avm2props':
        each(f, 'a', lambda: put(f))
        each(f, 'b', lambda: drop(f))
    elif kind == 'avm2keep':
        each(f, 'a', lambda: put(f))
    else:
        f.get(0).op('getproperty', 't').set(4)
        f.get(4).push(n).op('add').op('convert_i').set(5)
        each(f, 'a', lambda: (drop(f, 4), put(f, 5)))
        f.get(0).get(5).op('setproperty', 't')
    f.op('returnvoid')
    c = m.iinit
    c.get(0).op('newobject', 0).op('setproperty', 'o')
    c.get(0).op('getproperty', 'o').set(3)
    if kind != 'avm2props':
        each(c, 'fill', lambda: put(c))
    c.get(0).push('enterFrame').get(0).op('getproperty', 'tick').op('callpropvoid', 'addEventListener', 2)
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
elif kind in ('spawn', 'dup', 'empty', 'respawn', 'churn', 'clones'):
    def loop(body):
        body += A.set_var('i', A.get_var('i') + A.push(1) + A.ADD2)
        test = A.get_var('i') + A.push(n) + A._rec(0x48)          # Less2
        return A.set_var('i', 0) + body + test + A.if_(-(len(body + test) + 5))
    name = A.concat('c', A.get_var('i'))
    depth = A.get_var('i')
    sym = A.define_sprite(4, [put, b''])
    export = A.tag(56, struct.pack('<HH', 1, 4) + b'sym\0')
    alive = A.place_object2(5000, 2, name='alive', tx=0, ty=0)
    root = A.get_var('_root')
    attach = loop(A.call_method(root, 'attachMovie', 'sym', name, depth))
    if kind in ('dup', 'clones'):
        attach = loop(A.call_method(A.get_var('alive'), 'duplicateMovieClip', name, depth))
    if kind == 'empty':
        attach = loop(A.call_method(root, 'createEmptyMovieClip', name, depth))
    if kind in ('respawn', 'churn'):
        gone = loop(A.call_method(root + name + A._rec(0x4E), 'removeMovieClip')) if kind == 'churn' else b''
        body = A.do_action(gone + attach)
        A.swf_file(out, [alive + body, body], prefix=defs + sym + export)
    elif kind == 'clones':
        first = A.get_var('done') + A.push(1) + A._rec(0x49)      # Equals2
        A.swf_file(out, [alive + A.do_action(first + A.if_(len(attach + A.set_var('done', 1))) + attach + A.set_var('done', 1)), A.do_action(A.goto_frame(0) + A._rec(0x06))],
                   prefix=defs + sym + export)
    else:
        A.swf_file(out, [alive + A.do_action(attach + A.STOP)], prefix=defs + sym + export)
elif kind in ('swap', 'swapclip', 'move', 'rename') or kind.startswith('props'):
    SUB, LESS = A._rec(0x0B), A._rec(0x48)

    def loop(body, var='i'):
        body += A.set_var(var, A.get_var(var) + A.push(1) + A.ADD2)
        test = A.get_var(var) + A.push(n) + LESS
        return A.set_var(var, 0) + body + test + A.if_(-(len(body + test) + 5))
    i, root, o = A.get_var('i'), A.get_var('_root'), A.get_var('o')
    name = A.concat('c', i)
    mirror = A.push(n - 1) + i + SUB
    sym = A.define_sprite(4, [put, b''])
    export = A.tag(56, struct.pack('<HH', 1, 4) + b'sym\0')
    alive = A.place_object2(5000, 2, name='alive', tx=0, ty=0)

    def store(obj, key, value):
        return obj + key + value + A.SET_MEMBER
    if kind.startswith('props'):
        prefix = defs
        def drop(what):
            return o + what + A._rec(0x3A) + A.POP        # Delete
        first = A.set_var('o', A.push(0) + A._rec(0x43)) + A.set_var('t', 0)      # InitObject
        fill = loop(store(o, name, i))
        if kind == 'props':
            one = two = fill + loop(drop(name))
        elif kind == 'propsrev':
            one = two = fill + loop(drop(A.concat('c', mirror)))
        elif kind == 'propsqueue':
            t = A.get_var('t')
            one = two = loop(drop(A.concat('c', i + t + A.ADD2)) + store(o, A.concat('c', i + t + A.ADD2 + A.push(n) + A.ADD2), i)) \
                + A.set_var('t', t + A.push(n) + A.ADD2)
            first += fill
        else:
            def half(body):
                return loop(i + A.push(2) + A._rec(0x3F) + A.if_(len(body)) + body)     # Modulo
            step = A.store_register(1) + A.push(None) + A.EQUALS2
            walk = o + A.ENUMERATE2 + step + A.if_(5) + A.jump(-(len(step) + 10))
            one = two = half(drop(name)) + walk + half(store(o, name, i))
            first += fill
    else:
        prefix = defs + sym + export
        first = loop(A.call_method(root, 'attachMovie', 'sym', name, i))
        clip = root + name + A.GET_MEMBER
        if kind == 'swap':
            # every pair changes places once: later, the mirror asks for the depth it has already
            one = two = loop(A.call_method(clip, 'swapDepths', mirror))
        elif kind == 'swapclip':
            one = two = loop(A.call_method(clip, 'swapDepths', root + A.concat('c', mirror) + A.GET_MEMBER))
        elif kind == 'move':
            one = loop(A.call_method(clip, 'swapDepths', i + A.push(10000) + A.ADD2))
            two = loop(A.call_method(clip, 'swapDepths', i))
        else:
            one = loop(A.set_member(clip, '_name', A.concat('d', i)))
            two = loop(A.set_member(root + A.concat('d', i) + A.GET_MEMBER, '_name', name))
    start = A.get_var('done') + A.push(1) + A.EQUALS2
    init = first + A.set_var('done', 1)
    A.swf_file(out, [alive + A.do_action(start + A.if_(len(init)) + init + one), A.do_action(two)], prefix=prefix)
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
