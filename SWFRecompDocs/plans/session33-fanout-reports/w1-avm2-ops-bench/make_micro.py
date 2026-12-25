#!/usr/bin/env python3
"""Micro movie for the AVM2 operator and coercion costs: one method per loop.

    python3 make_micro.py OUT_DIR [ITERATIONS]

Writes OUT_DIR/avm2_ops_micro/{test.swf,test.toml,output.txt (empty),methods.txt}.
methods.txt maps the ABC method index to the loop's name (measure.py reads it).
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'ruffle-tests/tests/swfs/regression/_lib'))
import abcasm  # noqa: E402
from abcasm import Movie, u30  # noqa: E402

abcasm.OPS.update(ifnle=0x0D, ifngt=0x0E, ifnge=0x0F, ifle=0x16, ifgt=0x17, ifge=0x18, divide=0xA3, modulo=0xA4,
                  rshift=0xA6, urshift=0xA7, bitand=0xA8, bitxor=0xAA, lessequals=0xAE, greaterthan=0xAF,
                  greaterequals=0xB0, increment=0x91, decrement=0x93, convert_b=0x76, inclocal_i=0xC2, decrement_i=0xC1,
                  add_i=0xC5, subtract_i=0xC6, multiply_i=0xC7, not_=0x96)
abcasm.BRANCH |= {'ifnle', 'ifngt', 'ifnge', 'ifle', 'ifgt', 'ifge'}


class MultiMovie(Movie):
    """Movie plus plain classes: self.extra = [(name, base, [(slot, type)])], base first."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.extra = []

    def abc(self):
        for name, base, slots in self.extra:
            pass
        inits = []
        for name, base, slots in self.extra:
            ci = self.code()
            ci.op('returnvoid')
            ii = self.code()
            ii.get(0).op('pushscope').get(0).op('constructsuper', 0).op('returnvoid')
            inits.append((ci, ii))
        self.cinit.op('returnvoid')
        self.iinit.op('returnvoid')
        init = self.code()
        init.get(0).op('pushscope')
        for k, (name, base, slots) in enumerate(self.extra):
            init.op('getscopeobject', 0).lex(base).op('newclass', k + 1).op('initproperty', name)
        init.op('getscopeobject', 0).lex(self.base).op('newclass', 0).op('initproperty', self.name)
        init.op('returnvoid')
        methods = b''
        for c in self.methods:
            ret = getattr(c, 'ret', None)
            pt = getattr(c, 'ptypes', [None] * c.params)
            methods += u30(c.params) + (self.mn(ret) if ret else u30(0))
            methods += b''.join(self.mn(t) if t else u30(0) for t in pt) + u30(0) + b'\0'

        def inst(name, base, traits, ii):
            t = u30(len(traits))
            for n, kind, x in traits:
                t += self.mn(n) + bytes([kind]) + u30(0)
                t += u30(x) if kind == 1 else (self.mn(x) if x else u30(0)) + u30(0)
            return self.mn(name) + self.mn(base) + b'\x01' + u30(0) + u30(ii) + t
        insts = inst(self.name, self.base, self.traits, self.iinit.index)
        klass = u30(self.cinit.index) + u30(0)
        for (name, base, slots), (ci, ii) in zip(self.extra, inits):
            insts += inst(name, base, [(n, 0, t) for n, t in slots], ii.index)
            klass += u30(ci.index) + u30(0)
        n = 1 + len(self.extra)
        script = u30(init.index) + u30(n)
        for k, nm in enumerate([self.name] + [e[0] for e in self.extra]):
            script += self.mn(nm) + b'\x04' + u30(k + 1) + u30(k)
        bodies = b''.join(c.body(c.index) for c in self.methods)

        def pool(p, enc):
            return u30(len(p.items) + 1 if p.items else 0) + b''.join(enc(x) for x in p.items)
        return (struct.pack('<HH', 16, 46) + pool(self.int, u30) + u30(0) + pool(self.double, bytes)
                + pool(self.string, lambda s: u30(len(s.encode())) + s.encode())
                + pool(self.ns, lambda n: bytes([n[0]]) + u30(n[1]))
                + pool(self.nsset, lambda s: u30(len(s)) + b''.join(map(u30, s)))
                + pool(self.mname, lambda n: bytes([n[0]]) + b''.join(map(u30, n[1:])))
                + u30(len(self.methods)) + methods + u30(0) + u30(n) + insts + klass
                + u30(1) + script + u30(len(self.methods)) + bodies)


def build(N):
    m = MultiMovie()
    m.extra = [('A', 'Object', [('num', 'Number'), ('cnt', 'int'), ('any', None), ('link', 'A')]),
               ('B', 'A', []), ('C', 'B', []), ('D', 'C', []), ('E', 'D', []), ('X', 'Object', [])]
    names = []

    # locals: 1 = loop counter, 2 = result, 3.. = set up per loop
    def bench(name, setup, body):
        c = m.method('m_' + name)
        c.push(0).set(1).push(0).set(2)
        setup(c)
        c.op('jump', 'cond').loop('body')
        body(c)
        c.get(1).op('increment_i').op('convert_i').set(1)
        c.at('cond').get(1).push(N).op('iflt', 'body')
        c.trace(name, lambda: c.get(2)).op('returnvoid')
        names.append((c.index, name))
        m.iinit.get(0).op('callpropvoid', 'm_' + name, 0)

    def nothing(c):
        pass

    bench('empty', nothing, nothing)

    def add(name, a, b, conv=None):
        def setup(c):
            c.push(a).set(3).push(b).set(4)

        def body(c):
            c.get(3).get(4).op('add')
            if conv:
                c.op(conv)
            c.set(2)
        bench(name, setup, body)
    add('add_int_int', 5, 7)
    add('add_int_int_overflow', 2**31 - 1, 7)
    add('add_num_int', 1.5, 7)
    add('add_int_num', 7, 1.5)
    add('add_num_num', 1.5, 2.25)
    add('add_num_int_convd', 1.5, 7, 'convert_d')
    add('add_int_int_convi', 5, 7, 'convert_i')
    add('add_str_int', 'a', 7)

    def coerce(name, make, to='A'):
        def setup(c):
            if make is None:
                c.push(None)
            else:
                c.op('findpropstrict', make).op('constructprop', make, 0)
            c.op('coerce_a').set(3)
        bench(name, setup, lambda c: c.get(3).op('coerce', to).set(2))
    coerce('coerce_exact', 'A')
    for k, n in enumerate('BCDE'):
        coerce('coerce_sub%d' % (k + 1), n)
    coerce('coerce_null', None)

    def mixed(c):
        for i, n in ((3, 'A'), (4, 'E')):
            c.op('findpropstrict', n).op('constructprop', n, 0).op('coerce_a').set(i)
    bench('coerce_two_classes', mixed,
          lambda c: c.get(3).op('coerce', 'A').set(2).get(4).op('coerce', 'A').set(2))

    def wrong_setup(c):
        c.op('findpropstrict', 'X').op('constructprop', 'X', 0).op('coerce_a').set(3)
    # one #1034 per iteration would swamp the run: a single throw, outside the loop
    c = m.method('m_wrong')
    wrong_setup(c)
    c.at('t0').get(3).op('coerce', 'A').set(2).at('t1').op('returnvoid')
    c.at('h').set(4).trace('coerce_wrong', lambda: c.get(4)).op('returnvoid')
    c.catch('t0', 't1', 'h')
    m.iinit.get(0).op('callpropvoid', 'm_wrong', 0)

    def cmp(name, a, b, ops, target_op):
        def setup(c):
            c.push(a).set(3).push(b).set(4)

        def body(c):
            c.get(3).get(4)
            for o in ops:
                c.op(o)
            c.op(target_op, 'skip').push(1).set(2).at('skip')
        bench(name, setup, body)
    for t, a, b in (('int', 5, 7), ('num', 1.5, 2.5), ('mix', 1.5, 7)):
        cmp('iflt_' + t, a, b, [], 'iflt')
        cmp('ifge_' + t, a, b, [], 'ifge')
        cmp('lt_iftrue_' + t, a, b, ['lessthan'], 'iftrue')
        cmp('eq_iftrue_' + t, a, b, ['equals'], 'iftrue')

    def obj(c):
        c.op('findpropstrict', 'A').op('constructprop', 'A', 0).op('coerce', 'A').set(3)
        c.get(3).push(2.5).op('setproperty', 'num').get(3).push(3).op('setproperty', 'cnt')
    bench('get_num', obj, lambda c: c.get(3).op('getproperty', 'num').set(2))
    bench('get_int', obj, lambda c: c.get(3).op('getproperty', 'cnt').set(2))
    bench('set_num', obj, lambda c: c.get(3).push(1.5).op('setproperty', 'num'))
    bench('set_int', obj, lambda c: c.get(3).push(4).op('setproperty', 'cnt'))
    bench('set_link', obj, lambda c: c.get(3).get(3).op('setproperty', 'link'))
    # x.num += x.cnt : what a typed game loop looks like
    bench('get_add_set', obj, lambda c: (
        c.get(3).get(3).op('getproperty', 'num').get(3).op('getproperty', 'cnt').op('add').op('setproperty', 'num')))
    # ((i * 3) & 255) + 1, all int ops; and Number arithmetic with convert_d
    bench('int_ops', nothing, lambda c: (
        c.get(1).push(3).op('multiply').op('convert_i').push(255).op('bitand').push(1).op('add').op('convert_i')
        .set(2)))
    bench('num_ops', lambda c: c.push(1.5).set(3), lambda c: (
        c.get(3).push(0.5).op('multiply').get(1).op('add').op('convert_d').set(2)))
    return m, names


if __name__ == '__main__':
    out = Path(sys.argv[1]) / 'avm2_ops_micro'
    out.mkdir(parents=True, exist_ok=True)
    m, names = build(int(sys.argv[2]) if len(sys.argv) > 2 else 2000)
    m.save(out / 'test.swf')
    (out / 'test.toml').write_text('num_ticks = 1\n')
    (out / 'output.txt').write_text('')
    (out / 'methods.txt').write_text(''.join('%d %s\n' % x for x in names))
