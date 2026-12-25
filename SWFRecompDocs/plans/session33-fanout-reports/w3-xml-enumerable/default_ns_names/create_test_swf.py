#!/usr/bin/env python3
"""XML names under `default xml namespace = "u"`: a static name with a namespace set (what AS3 compilers write), a
static QName, a runtime name; reads, `with`, writes, delete, child / elements / descendants / attribute.

Usage: create_test_swf.py [out.swf]   (needs the repo's regression/_lib; run it from the repo root)"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
LIB = Path('ruffle-tests/tests/swfs/regression/_lib')
sys.path.insert(0, str(LIB.resolve()))
# abcasm writes no method flags; the constructor needs SET_DXNS (0x40) for its `default xml namespace`.
import types  # noqa: E402
_src = (LIB / 'abcasm.py').read_text()
_old = "u30(0) * c.params + u30(0) + b'\\0'"
assert _src.count(_old) == 1
abcasm = types.ModuleType('abcasm')
abcasm.__file__ = str(LIB.resolve() / 'abcasm.py')
exec(compile(_src.replace(_old, "u30(0) * c.params + u30(0) + bytes([getattr(c, 'flags', 0)])"), 'abcasm', 'exec'),
     abcasm.__dict__)
abcasm.OPS.update(in_=0xB4, pushwith=0x1C, nextvalue=0x23)
abcasm.MN_OPS.update(findproperty=0x5E, getdescendants=0x59, deleteproperty=0x6A)
Movie, u30 = abcasm.Movie, abcasm.u30

SRC = '<a xmlns:n="u" b="1" n:c="2"><d f="3">1</d><n:e/><?pi x?>text</a>'
m = Movie(version=15)
c = m.iinit
count = 0


def guarded(label, fn):
    """trace(label, <value of fn>), or label and the errorID."""
    global count
    count += 1
    a, b, h, e = (f'{k}{count}' for k in 'abhe')
    c.at(a).trace(label, fn).at(b).op('jump', e)
    c.at(h).get(0).op('pushscope').set(9)
    c.trace(label, 'throws', lambda: c.get(9).op('getproperty', 'errorID')).at(e)
    c.catch(a, b, h)


def new(cls, *args):
    def fn():
        c.op('findpropstrict', cls)
        for x in args:
            x() if callable(x) else c.push(x)
        c.op('constructprop', cls, len(args))
    return fn


def push(v):
    return v if callable(v) else (lambda: c.push(v))


def call(obj, name, *args):
    def fn():
        obj()
        for x in args:
            push(x)()
        c.op('callproperty', name, len(args))
    return fn


def local(i):
    return lambda: c.get(i)


def proto(cls, name=None):
    def fn():
        c.lex(cls).op('getproperty', 'prototype')
        if name:
            c.op('getproperty', name)
    return fn




_mn = m.mn


def mn(name):
    """'set:d' is a Multiname over {public, "w"}, 'set:@b' its attribute form; '@b' is a QNameA."""
    if name and name.startswith('set:'):
        attr = name[4] == '@'
        return u30(m.mname((0x0E if attr else 0x09, m.string(name[5 if attr else 4:]),
                            m.nsset((m._ns(''), m._ns('w'))))))
    if name and name[0] == '@':
        return u30(m.mname((0x0D, m._ns(''), m.string(name[1:]))))
    return _mn(name)


m.mn = mn
c.lex('XML').push(False).op('setproperty', 'prettyPrinting')
c.flags = 0x40
for title, uri in (('the unnamed one', ''), ('"u"', 'u')):
    c.trace(f'// default xml namespace: {title}')
    new('XML', '<a xmlns:n="u" xmlns:p="w" b="1" n:c="2" p:g="3"><d>1</d><n:e>2</n:e><p:h>3</p:h></a>')(); c.set(1)
    c.b += b'\x06' + u30(m.string(uri))
    for n in ('d', 'e', 'h', '@b', '@c', '@g'):
        for k in ('', 'set:'):
            guarded(f'xml.{k}{n}', call(lambda: c.get(1).op('getproperty', k + n), 'AS3:length'))
            guarded(f'xml..{k}{n}', call(lambda: c.get(1).op('getdescendants', k + n), 'AS3:length'))
            if n[0] != '@':
                c.get(1).op('pushwith').op('findproperty', k + n).get(1).op('strictequals').set(9).op('popscope')
                c.trace(f'with (xml) {k}{n}', local(9))
        guarded(f'xml["{n}"]', call(lambda: c.get(1).push(n).op('getproperty', None), 'AS3:length'))
        for f in ('child', 'elements', 'descendants', 'attribute'):
            guarded(f'xml.{f}("{n}")', call(call(local(1), 'AS3:' + f, n.strip('@') if f == 'attribute' else n),
                                            'AS3:length'))
    for q in (('', 'd'), ('v', 'd'), ('u', 'e'), ('v', 'e')):
        for f in ('child', 'elements', 'descendants'):
            guarded(f'xml.{f}(QName({q[0]}, {q[1]}))', call(call(local(1), 'AS3:' + f, new('QName', *q)), 'AS3:length'))
    for k in ('x', 'set:x', '@x', 'set:@x'):
        new('XML', '<r xmlns=""/>')(); c.set(2)
        guarded(f'r.{k} = 1', lambda: (c.get(2).push('1').op('setproperty', k), call(local(2), 'AS3:toXMLString')()))
    for k in ('x', '@x'):
        new('XML', '<r xmlns=""/>')(); c.set(2)
        guarded(f'r["{k}"] = 1',
                lambda: (c.get(2).push(k).push('1').op('setproperty', None), call(local(2), 'AS3:toXMLString')()))
    for k in ('x', 'set:x'):
        new('XML', '<r xmlns=""/>')(); c.set(2)
        guarded(f'r.{k}[0] = "t"', lambda: (c.get(2).op('getproperty', k).push('0').push('t')
                                                       .op('setproperty', None), call(local(2), 'AS3:toXMLString')()))
    for k in ('d', 'set:e'):
        guarded(f'delete xml.{k}', lambda: (c.get(1).op('deleteproperty', k).op('pop'),
                                            call(local(1), 'AS3:toXMLString')()))
c.trace('done')
m.save(sys.argv[1] if len(sys.argv) > 1 else HERE / 'test.swf')
