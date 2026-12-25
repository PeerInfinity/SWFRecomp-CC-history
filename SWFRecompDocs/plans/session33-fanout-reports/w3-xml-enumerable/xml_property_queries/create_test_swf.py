#!/usr/bin/env python3
"""XML / XMLList: hasOwnProperty, in, propertyIsEnumerable, setPropertyIsEnumerable, for..in, the prototypes, with(xml).

Usage: create_test_swf.py [out.swf]   (needs the repo's regression/_lib; run it from the repo root or set SWFRECOMP_ROOT)"""
import os
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
LIB = Path(os.environ.get('SWFRECOMP_ROOT', '.')) / 'ruffle-tests/tests/swfs/regression/_lib'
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
abcasm.MN_OPS.update(findproperty=0x5E)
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


undefined = (lambda: c.op('pushundefined'))
VALUES = [(repr(v).replace("'", '"'), v) for v in (
    'd', 'e', 'f', 'pi', '@b', '@c', '@f', '@*', '@', '*', '', '0', '1', '4', '01', 'copy', 'setName', 'notification',
    'hasOwnProperty', 'isPrototypeOf', 'length', 0, 1, 4, -1, 0.5)] + [('null', None), ('undefined', undefined)]
for uri, name in ((None, 'e'), ('', 'e'), ('u', 'e'), ('u', 'd'), ('v', 'd'), ('u', '*'), ('', 'pi'), ('', '@b'),
                  ('u', '@c'), ('u', '0')):
    VALUES.append((f'QName({uri}, {name})', new('QName', uri, name)))
VALUES.append(('Namespace(d)', new('Namespace', 'd')))

c.lex('XML').push(False).op('setproperty', 'ignoreProcessingInstructions')
new('XML', SRC)(); c.set(1)
call(local(1), 'AS3:children')(); c.set(2)
new('XML', '<r><a b="1"><d/></a><a/></r>')(); call(lambda: None, 'AS3:elements', 'a')(); c.set(3)
new('XML', 'text')(); c.set(4)
new('XMLList')(); c.set(5)
new('Object')(); c.set(6)
NAMES = {1: 'xml', 2: 'children', 3: 'elements', 4: 'text', 5: 'empty'}
for i, title in NAMES.items():
    c.trace('// ' + title)
    for label, v in VALUES:
        if i > 3 and label not in ('"d"', '"*"', '"0"', '0', '1', 'null', 'QName(u, e)'):
            continue
        guarded(f'{title}.hasOwnProperty({label})', call(local(i), 'AS3:hasOwnProperty', v))
        guarded(f'{label} in {title}', lambda: (push(v)(), c.get(i).op('in_')))
    guarded(f'{title}.hasOwnProperty()', call(local(i), 'AS3:hasOwnProperty'))

c.trace('// prototypes')
for cls, i in (('XML', 1), ('XMLList', 2)):
    for n in ('copy', 'hasOwnProperty', 'propertyIsEnumerable', 'namespace', 'notification', 'valueOf', 'toJSON'):
        guarded(f'{cls}.prototype.hasOwnProperty({n})', call(proto(cls), 'AS3:hasOwnProperty', n))
        guarded(f'{cls}.prototype.propertyIsEnumerable({n})', call(proto(cls), 'AS3:propertyIsEnumerable', n))
    for f, arg in (('hasOwnProperty', 'd'), ('hasOwnProperty', new('QName', 'u', 'e')), ('propertyIsEnumerable', '0'),
                   ('propertyIsEnumerable', 0.5), ('nodeKind', 0), ('toString', 0)):
        for r in (1, 2, 5, 6):
            if f == 'toString' and r != 6:
                continue
            who = NAMES.get(r, 'object')
            guarded(f'{cls}.prototype.{f}.call({who}, {arg if not callable(arg) else "QName(u, e)"})',
                    call(proto(cls, f), 'AS3:call', local(r), arg))
    guarded(f'Object.prototype.hasOwnProperty.call({NAMES[i]}, QName(u, e))',
            call(proto('Object', 'hasOwnProperty'), 'AS3:call', local(i), new('QName', 'u', 'e')))

c.trace('// setPropertyIsEnumerable')
for i in (1, 2, 5):
    for n in ('0', 'd', 'copy'):
        guarded(f'{NAMES[i]}.setPropertyIsEnumerable({n}, false)',
                call(local(i), 'setPropertyIsEnumerable', n, False))
    guarded(f'{NAMES[i]}.propertyIsEnumerable(0)', call(local(i), 'AS3:propertyIsEnumerable', '0'))

c.trace('// for..in, with one property added to each prototype')
for cls in ('XML', 'XMLList'):
    proto(cls)(); c.push('added').op('setproperty', 'extra')
    proto(cls)(); c.push('7').push('seven').op('setproperty', None)
    guarded(f'{cls}.prototype.propertyIsEnumerable(extra)', call(proto(cls), 'AS3:propertyIsEnumerable', 'extra'))
for i in (1, 3, 5):
    guarded(f'"extra" in {NAMES[i]}', lambda: c.push('extra').get(i).op('in_'))
    guarded(f'"7" in {NAMES[i]}', lambda: c.push('7').get(i).op('in_'))
    guarded(f'7 in {NAMES[i]}', lambda: c.push(7).get(i).op('in_'))
for i in (1, 3, 5):
    c.get(i).set(7).push(0).set(8).op('jump', f'test{i}').loop(f'loop{i}')
    # The order of the added properties is hash order: print only the index names.
    c.get(7).get(8).op('nextname').op('coerce_a').set(9)
    c.get(9).push('extra').op('ifeq', f'test{i}').get(9).push('7').op('ifeq', f'test{i}')
    c.trace(f'for (n in {NAMES[i]})', local(9), lambda: c.get(7).get(8).op('nextvalue').op('convert_s'))
    c.at(f'test{i}').op('hasnext2', 7, 8).op('iftrue', f'loop{i}')

c.trace('// with (xml): is the name found on the XML?')
for i in (1, 3, 4):
    for n in ('AS3:hasOwnProperty', 'AS3:nodeKind', 'nodeKind', 'hasOwnProperty', 'd', 'e', 'pi', 'nothing', 'extra',
              'visible', 'name'):
        c.get(i).op('pushwith')
        c.op('findproperty', n).get(i).op('strictequals').set(9).op('popscope')
        c.trace(f'with ({NAMES[i]}) {n}', local(9))
    c.get(i).op('pushwith').op('findpropstrict', 'AS3:hasOwnProperty').push('@b')
    c.op('callproperty', 'AS3:hasOwnProperty', 1).set(9).op('popscope')
    c.trace(f'with ({NAMES[i]}) hasOwnProperty("@b")', local(9))

c.trace('// default xml namespace = "u"')
c.flags = 0x40
c.b += b'\x06' + u30(m.string('u'))
for label, v in VALUES:
    if label in ('"d"', '"e"', '"@b"', '"@c"', '"0"', 'QName(None, e)', 'QName(, e)', 'QName(v, d)', 'QName(u, *)'):
        guarded(f'xml.hasOwnProperty({label})', call(local(1), 'AS3:hasOwnProperty', v))
        guarded(f'{label} in xml', lambda: (push(v)(), c.get(1).op('in_')))
for n in ('d', 'e'):
    guarded(f'xml.{n}.length()', call(lambda: c.get(1).op('getproperty', n), 'AS3:length'))
    c.get(1).op('pushwith').op('findproperty', n).get(1).op('strictequals').set(9).op('popscope')
    c.trace(f'with (xml) {n}', local(9))
c.trace('done')
m.save(sys.argv[1] if len(sys.argv) > 1 else HERE / 'test.swf')
