#!/usr/bin/env python3
"""Random movies that print an order.  w3-delete-property-order-gen.py <kind> <seed> <out.swf> [swf version]

props   set, delete, re-insert, hide (ASSetPropFlags), watch-free getters (addProperty) on a plain object, a
        function, an array, a clip and an instance with a prototype; for..in after every few steps
clips   attachMovie, removeMovieClip, swapDepths(number | clip | name), _name = ... on a flat set of clips, some with
        the same name; getDepth and _target of each, and for..in over the parent, after every few steps
avm2    set and delete string, integer, negative, fraction and object keys on an Object and a Dictionary, with for..in
        and for each..in, and one delete inside a for..in

Straight-line code: compare the traces of two builds of the runtime.  Nothing here says what Flash does.
"""
import random
import struct
import sys
from pathlib import Path
ROOT = next(up for up in Path(__file__).resolve().parents if (up / 'ruffle-tests').is_dir())
sys.path.insert(0, str(ROOT / 'ruffle-tests/tests/swfs/regression/_lib'))
import avm1asm as A

kind, seed, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
version = int(sys.argv[4]) if len(sys.argv) > 4 else 8
R = random.Random(seed)

if kind == 'avm2':
    import abcasm
    abcasm.MN_OPS['deleteproperty'] = 0x6A
    abcasm.OPS['nextvalue'] = 0x23
    m = abcasm.Movie()
    c = m.iinit
    c.op('newobject', 0).op('coerce_a').set(1)
    c.op('findpropstrict', 'flash.utils.Dictionary').op('constructprop', 'flash.utils.Dictionary', 0).op('coerce_a').set(2)
    c.op('newobject', 0).op('coerce_a').set(3)
    c.op('newobject', 0).op('coerce_a').set(4)
    lab = [0]
    keys = [f'k{i}' for i in range(45)] + list(range(40)) + ['7', '007', '-3', -3, 1.5, '4294967295', 2147483647] + [('obj', 3), ('obj', 4)]

    def key(k):
        c.get(k[1]) if isinstance(k, tuple) else c.push(k)

    def walk(o, op, kill=None):
        lab[0] += 1
        top = f'L{lab[0]}'
        c.push('').op('coerce_s').set(5)
        c.get(o).op('coerce_a').set(6)
        c.push(0).set(7)
        c.op('jump', top + 't')
        c.loop(top)
        c.get(6).get(7).op(op).op('coerce_a').set(8)
        c.get(5).get(8).op('add').push(',').op('add').op('coerce_s').set(5)
        if kill is not None:
            c.get(o)
            key(kill)
            c.op('deleteproperty', None).op('pop')
        c.at(top + 't')
        c.op('hasnext2', 6, 7).op('iftrue', top)
        c.trace(5) if False else c.op('findpropstrict', 'trace').get(5).op('callpropvoid', 'trace', 1)
    for step in range(420):
        o, k = R.choice((1, 2)), R.choice(keys)
        if R.random() < (0.72 if step % 200 < 120 else 0.3):
            c.get(o)
            key(k)
            c.push(step).op('setproperty', None)
        else:
            c.get(o)
            key(k)
            c.op('deleteproperty', None).op('pop')
        if step % 14 == 13:
            for o in (1, 2):
                walk(o, 'nextname')
                walk(o, 'nextvalue')
        if step % 70 == 69:
            walk(R.choice((1, 2)), 'nextname', R.choice(keys))
    m.save(out, frames=1)
    sys.exit()

DELETE, INIT, NOT = A._rec(0x3A), A._rec(0x43), A._rec(0x12)
code = []


def func(body, args=()):
    return A._rec(0x9B, b'\0' + struct.pack('<H', len(args)) + b''.join(a.encode() + b'\0' for a in args) + struct.pack('<H', len(body)))


def call(name, *args):
    return b''.join(reversed(args)) + A.push(len(args)) + A.push(name) + A.CALL_FUNCTION + A.POP


def show(tag, obj):
    return A.for_in_concat(obj, 's') + A.trace_expr(tag + ' ', A.get_var('s'))


if kind == 'props':
    RETURN = A._rec(0x3E)
    getter = A.push('G') + RETURN
    ctor = b''
    init = A.set_var('o', A.push(0) + INIT) + A.set_var('a', A.push(0) + A._rec(0x42))
    init += A.set_var('f', func(ctor) + ctor)
    init += A.set_var('g', func(getter) + getter)
    init += A.set_var('p', A.push(0, 'f') + A._rec(0x40))
    init += A.set_var('m', A.get_var('mc'))
    init += b''.join(A.set_member(A.get_var('f') + A.push('prototype') + A.GET_MEMBER, f'k{i}', A.push('P')) for i in range(0, 50, 7))
    code.append(init)
    keys = [f'k{i}' for i in range(50)] + ['K3', 'K30', '5', '1', '12']
    objs = 'oafpm'
    for step in range(900):
        o, k, r = A.get_var(R.choice(objs)), R.choice(keys), R.random()
        grow = step % 300 < 190
        if r < (0.62 if grow else 0.25):
            code.append(A.set_member(o, k, A.push(step)))
        elif r < 0.93:
            code.append(o + A.push(k) + DELETE + A.POP)
        elif r < 0.96:
            code.append(call('ASSetPropFlags', o, A.push(R.choice((k, 'k1,k2,k9,k40'))), A.push(R.choice((0, 1, 1, 3, 2))), A.push(R.choice((0, 7)))))
        else:
            code.append(A.call_method(o, 'addProperty', k, A.get_var('g'), A.push(None)))
        if step % 25 == 24:
            code += [show(x, A.get_var(x)) for x in objs]
            code += [A.trace_expr('v ', A.get_var(x) + A.push(R.choice(keys)) + A.GET_MEMBER) for x in objs]
    shape = A.define_shape_rect(1, 4, 4)
    prefix, extra = shape + A.define_sprite(2, [A.place_object2(1, 1, tx=0, ty=0)]), A.place_object2(900, 2, name='mc', tx=0, ty=0)
else:
    shape = A.define_shape_rect(1, 4, 4)
    prefix = shape + A.define_sprite(4, [A.place_object2(1, 1, tx=0, ty=0)]) + A.tag(56, struct.pack('<HH', 1, 4) + b'sym\0')
    extra = A.place_object2(900, 4, name='par', tx=0, ty=0) + b''.join(A.place_object2(d, 4, name=f'n{d % 9}', tx=0, ty=0) for d in range(910, 930))
    names = [f'n{i}' for i in range(24)] + ['N3', 'par2']
    for step in range(160):
        par = A.get_var(R.choice(('_root', 'par')))
        n, q, r = R.choice(names), R.choice(names), R.random()
        clip = par + A.push(n) + A.GET_MEMBER
        d = R.randrange(1, 40)
        if r < 0.35:
            code.append(A.call_method(par, 'attachMovie', 'sym', n, d))
        elif r < 0.45:
            code.append(A.call_method(clip, 'removeMovieClip'))
        elif r < 0.62:
            code.append(A.call_method(clip, 'swapDepths', d))
        elif r < 0.72:
            code.append(A.call_method(clip, 'swapDepths', par + A.push(q) + A.GET_MEMBER))
        elif r < 0.8:
            code.append(A.call_method(clip, 'swapDepths', q))
        elif r < 0.95:
            code.append(A.set_member(clip, '_name', A.push(q)))
        else:
            code.append(A.call_method(clip, 'duplicateMovieClip', q, d))
        if step % 16 == 15:
            for p in ('_root', 'par'):
                code.append(show(p, A.get_var(p)))
                for x in names:
                    c = A.get_var(p) + A.push(x) + A.GET_MEMBER
                    code.append(A.trace_expr(p + '.' + x + ' ', A.call_method(c, 'getDepth', discard=False), ' ', c + A.push('_target') + A.GET_MEMBER, ' ', c))
                for x in range(0, 40, 3):
                    code.append(A.trace_expr(f'{x} ', A.call_method(A.get_var(p), 'getInstanceAtDepth', x, discard=False)))
# a few actions per frame, so that the display list settles between them
chunks = [b''.join(code[i:i + 100]) for i in range(0, len(code), 100)]
A.swf_file(out, [(extra if i == 0 else b'') + A.do_action(x) for i, x in enumerate(chunks)] + [A.do_action(A.STOP)], version=version, prefix=prefix)
