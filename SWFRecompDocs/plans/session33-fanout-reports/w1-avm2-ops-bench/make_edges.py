#!/usr/bin/env python3
"""Edge cases of the AVM2 operators and coercions: every pair of operand kinds, one trace line per result.

    python3 make_edges.py OUT_DIR        -> OUT_DIR/avm2_ops_edges/{test.swf,test.toml,output.txt (empty)}

Each result is traced as "typeof value 1/value", so that -0 and the String "0" are visible.
"""
import sys
from pathlib import Path

from make_micro import MultiMovie

BIN = ['add', 'subtract', 'multiply', 'divide', 'modulo', 'add_i', 'subtract_i', 'multiply_i', 'bitand', 'bitor',
       'bitxor', 'lshift', 'rshift', 'urshift', 'equals', 'strictequals', 'lessthan', 'lessequals', 'greaterthan',
       'greaterequals']
UN = ['increment', 'decrement', 'increment_i', 'decrement_i', 'negate', 'not_', 'convert_b', 'convert_d', 'convert_i',
      'convert_u', 'convert_s', 'coerce_s']
VALS = [('0', 0), ('5', 5), ('-1', -1), ('max', 2**31 - 1), ('min', -2**31), ('uint', 4294967295.0), ('2^28-1', 2**28 - 1), ('2^28', 2**28),
        ('-2^28', -2**28), ('-2^28-1', -2**28 - 1), ('1.5', 1.5),
        ('-0', -0.0), ('nan', float('nan')), ('inf', float('inf')), ('2^32+5', 4294967301.0), ('1e20', 1e20),
        ('2^63', 2.0**63), ('-2^63', -2.0**63), ('-2.5e9', -2500000000.5), ('true', True), ('null', None),
        ('undef', 'UNDEF'), ('str7', '7'), ('strx', 'x'), ('empty', ''), ('snull', 'SNULL'), ('date', 'DATE'),
        ('a', 'OBJA'), ('b', 'OBJB'), ('E', 'E'), ('X', 'X'), ('sprite', 'SPRITE')]
TYPES = ['int', 'uint', 'Number', 'Boolean', 'String', 'Object', 'A', 'C', 'Date', 'flash.events.IEventDispatcher',
         'flash.display.DisplayObject']


def build():
    m = MultiMovie()
    slots = [('s_' + t.rpartition('.')[2], t) for t in TYPES]
    m.extra = [('A', 'Object', []), ('B', 'A', []), ('C', 'B', []), ('D', 'C', []), ('E', 'D', []), ('X', 'Object', []),
               ('Slots', 'Object', slots)]
    c = m.iinit
    for k, name in ((1, 'va'), (2, 'vb')):                # valueOf functions that say when they run
        v = m.method(name)
        v.trace('valueOf ' + name).push(k).op('returnvalue')
    m.slot('vals')
    m.slot('names')
    for name in ('oa', 'ob', 'dt', 'e', 'x', 'sp', 'slots'):
        m.slot(name)
    for name, cls in (('oa', 'Object'), ('ob', 'Object'), ('e', 'E'), ('x', 'X'), ('sp', 'flash.display.Sprite'),
                      ('slots', 'Slots')):
        c.get(0).op('findpropstrict', cls).op('constructprop', cls, 0).op('setproperty', name)
    c.get(0).op('findpropstrict', 'Date').push(981152406000.0).op('constructprop', 'Date', 1).op('setproperty', 'dt')
    c.get(0).op('getproperty', 'oa').get(0).op('getproperty', 'va').op('setproperty', 'valueOf')
    c.get(0).op('getproperty', 'ob').get(0).op('getproperty', 'vb').op('setproperty', 'valueOf')

    sh = m.method('show', 2)                              # show(label, value)
    sh.trace(lambda: (sh.get(1).push(' ').op('add').get(2).op('typeof_').op('add').push(' ').op('add')
                      .get(2).op('convert_s').op('add').push(' ').op('add')
                      .push(1).get(2).op('typeof_').push('number').op('equals').op('iftrue', 'n').op('pop').push('')
                      .op('coerce_a').op('jump', 'j').at('n').get(2).op('divide').op('coerce_a').at('j').op('add')))
    sh.op('returnvoid')

    def push(c, v):
        slot = {'OBJA': 'oa', 'OBJB': 'ob', 'DATE': 'dt', 'E': 'e', 'X': 'x', 'SPRITE': 'sp'}.get(v)
        if slot:
            return c.get(0).op('getproperty', slot)
        if v == 'UNDEF':
            return c.op('pushundefined')
        if v == 'SNULL':
            return c.op('pushnull').op('coerce_s')
        return c.push(v)

    c.get(0)
    for la, v in VALS:
        push(c, v)
    c.op('newarray', len(VALS)).op('setproperty', 'vals').get(0)
    for la, v in VALS:
        c.push(la)
    c.op('newarray', len(VALS)).op('setproperty', 'names')

    def item(c, arr, i):
        c.get(0).op('getproperty', arr).get(i).op('getproperty', None)

    def loop(name, head, loops, bodies):
        """for i (local 1) [for j (local 2)]: show(names[i] head names[j], body), or the error. Called twice."""
        t = m.method(name)
        for r in ('', '2'):
            t.push(0).set(1).loop('i' + r).push(0).set(2).loop('j' + r)
            for k, body in enumerate(bodies):
                u = '%d%s' % (k, r)
                item(t, 'names', 1)
                t.push(' %s%s ' % (r, head if len(bodies) == 1 else head + '/%d' % k)).op('add')
                if loops == 2:
                    item(t, 'names', 2)
                    t.op('add')
                t.op('coerce_a').set(4).at('a' + u).get(0).get(4)
                body(t)
                t.op('callpropvoid', 'show', 2).at('b' + u).op('jump', 'e' + u)
                t.at('h' + u).set(3).get(0).op('pushscope').trace(lambda: t.get(4), lambda: t.get(3)).at('e' + u)
                t.catch('a' + u, 'b' + u, 'h' + u)
            if loops == 2:
                t.get(2).op('increment_i').set(2).get(2).push(len(VALS)).op('iflt', 'j' + r)
            t.get(1).op('increment_i').set(1).get(1).push(len(VALS)).op('iflt', 'i' + r)
            if loops == 2:
                break
        t.op('returnvoid')
        m.iinit.get(0).op('callpropvoid', name, 0)
    for op in BIN:
        loop('bin_' + op, op, 2, [lambda t: (item(t, 'vals', 1), item(t, 'vals', 2), t.op(op))])
    for op in UN:
        loop('un_' + op, op, 1, [lambda t: (item(t, 'vals', 1), t.op(op))])
    # a slot write and a slot read through a typed null: #1009 each time
    loop('null_receiver', 'null receiver', 1, [
        lambda t: (t.op('pushnull').op('coerce', 'Slots'), item(t, 'vals', 1), t.op('setproperty', 's_int'), t.push(0)),
        lambda t: t.op('pushnull').op('coerce', 'Slots').op('getproperty', 's_int')])
    # coercion to each type three ways: the op, a typed slot, a typed parameter and return. The second pass goes
    # through the filled caches; the classes change from one value to the next.
    for ty in TYPES:
        short = ty.rpartition('.')[2]
        idm = m.method('p_' + short, 1)
        idm.ptypes = [ty]
        idm.ret = ty
        idm.get(1).op('returnvalue')
        loop('ty_' + short, 'as ' + short, 1, [
            lambda t: (item(t, 'vals', 1), t.op('coerce', ty)),
            lambda t: (t.get(0).op('getproperty', 'slots'), item(t, 'vals', 1), t.op('setproperty', 's_' + short),
                       t.get(0).op('getproperty', 'slots').op('getproperty', 's_' + short)),
            lambda t: (t.get(0), item(t, 'vals', 1), t.op('callproperty', 'p_' + short, 1))])
    return m


if __name__ == '__main__':
    import abcasm
    abcasm.OPS['typeof_'] = 0x95
    out = Path(sys.argv[1]) / 'avm2_ops_edges'
    out.mkdir(parents=True, exist_ok=True)
    build().save(out / 'test.swf')
    (out / 'test.toml').write_text('num_ticks = 1\n')
    (out / 'output.txt').write_text('')
