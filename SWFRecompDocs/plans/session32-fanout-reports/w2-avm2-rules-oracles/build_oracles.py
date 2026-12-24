#!/usr/bin/env python3
"""Build the oracle SWFs of w2-avm2-rules.

usage: build_oracles.py <ruffle-tests/tests/swfs> <output dir>
Needs <ruffle-tests/tests/swfs>/regression/_lib/abcasm.py and the avm2 mirror. Writes
<output dir>/<name>/test.swf for each name; what to run and compare is in w2-avm2-rules-report.md.

timer_stack    getStackTrace() in listeners of a Timer, setTimeout, enterFrame and a script's own
               dispatchEvent, then a Timer listener that throws (SWF 18)
weak_unread    weak dictionaries that are read ONCE each, one per frame 1, 2, 4, ... 64, then with
               3,000 allocations per frame; keys: Object, Sprite
weak_kinds     one weak key of each kind, counted on every frame
blend_zero     11 blend modes onto alpha 0, and from source alpha 0, with 3 destination colours
atom_min       numeric Array.sort on both sides of -2^31, -2^28 and 2^31 (SWF 10)
script_order_* the corpus button with BOTH up records kept (w1's builder dropped one)
"""
import os
import struct
import sys
import zlib

DICT = 'flash.utils.Dictionary'
BD = 'flash.display.BitmapData'


def out_path(out, name):
    os.makedirs(os.path.join(out, name), exist_ok=True)
    print(name)
    return os.path.join(out, name, 'test.swf')


def new(c, cls, *args):
    c.op('findpropstrict', cls)
    for a in args:
        a() if callable(a) else c.push(a)
    return c.op('constructprop', cls, len(args))


def timer_stack(out):
    m = Movie(version=18, base='flash.display.MovieClip')
    m.slot('t')
    m.slot('t2')

    def stack_method(name, params):
        f = m.method(name, params=params)
        f.push(name + ': ')
        new(f, 'Error', 'x').op('callproperty', 'getStackTrace', 0).op('add')
        f.set(3)
        f.trace(lambda: f.get(3))
        return f
    for name in ('onTimer', 'onComplete', 'onFrame', 'onCustom'):
        stack_method(name, 1).op('returnvoid')
    stack_method('onTimeout', 0).op('returnvoid')
    f = m.method('onThrow', params=1)
    f.op('findpropstrict', 'Error').push('thrown').op('constructprop', 'Error', 1).b.append(0x03)   # throw
    c = m.iinit

    def listen(target, event, name):
        target()
        c.push(event).get(0).op('getproperty', name).op('callpropvoid', 'addEventListener', 2)
    c.get(0)
    new(c, 'flash.utils.Timer', 20, 2).op('setproperty', 't')
    c.get(0)
    new(c, 'flash.utils.Timer', 200, 1).op('setproperty', 't2')
    t = lambda: c.get(0).op('getproperty', 't')     # noqa: E731
    t2 = lambda: c.get(0).op('getproperty', 't2')   # noqa: E731
    listen(t, 'timer', 'onTimer')
    listen(t, 'timerComplete', 'onComplete')
    listen(t2, 'timer', 'onThrow')
    listen(lambda: c.get(0), 'frameConstructed', 'onFrame')
    listen(lambda: c.get(0), 'custom', 'onCustom')
    c.get(0)
    new(c, 'flash.events.Event', 'custom').op('callpropvoid', 'dispatchEvent', 1)
    c.op('findpropstrict', 'flash.utils.setTimeout').get(0).op('getproperty', 'onTimeout').push(60)
    c.op('callpropvoid', 'flash.utils.setTimeout', 2)
    t().op('callpropvoid', 'start', 0)
    t2().op('callpropvoid', 'start', 0)
    m.save(out_path(out, 'timer_stack'))


def weak_common(m):
    f = m.method('count', params=1)                    # count(dictionary)
    f.push(0).set(2).push(0).set(3).get(1).op('coerce_a').set(4).op('jump', 'test').loop('loop')
    f.get(2).op('increment_i').op('convert_i').set(2)
    f.at('test').op('hasnext2', 4, 3).op('iftrue', 'loop').op('kill', 4).get(2).op('returnvalue')
    s = m.method('alloc', params=1)                    # alloc(n)
    s.push(0).set(2).op('jump', 'test').loop('loop')
    s.op('findpropstrict', 'Object').op('constructprop', 'Object', 0).op('pop')
    s.get(2).op('increment_i').op('convert_i').set(2)
    s.at('test').get(2).get(1).op('iflt', 'loop').op('returnvoid')
    m.slot('n', 'int')
    t = m.method('tick', params=1)
    m.iinit.get(0).push('enterFrame').get(0).op('getproperty', 'tick').op('callpropvoid', 'addEventListener', 2)
    t.get(0).get(0).op('getproperty', 'n').op('increment_i').op('setproperty', 'n')
    return t


def add_dict(m, name, key):
    m.slot(name)
    c = m.iinit
    c.get(0)
    new(c, DICT, True).op('initproperty', name)
    c.get(0).op('getproperty', name)
    key(c)
    c.push(1).op('setproperty', None)


def weak_unread(out):
    m = Movie(version=15, base='flash.display.MovieClip')
    t = weak_common(m)
    reads = [1, 2, 4, 8, 16, 32, 64, 66, 68, 72, 80, 100]     # allocations start at frame 65
    t.get(0).op('getproperty', 'n').push(65).op('iflt', 'quiet')
    t.get(0).push(3000).op('callpropvoid', 'alloc', 1).at('quiet')
    for i, frame in enumerate(reads):
        add_dict(m, 'o%d' % i, lambda c: new(c, 'Object'))
        add_dict(m, 's%d' % i, lambda c: new(c, 'flash.display.Sprite'))
        t.get(0).op('getproperty', 'n').push(frame).op('ifne', 'skip%d' % i)
        t.trace(frame, lambda: t.get(0).get(0).op('getproperty', 'o%d' % i).op('callproperty', 'count', 1),
                lambda: t.get(0).get(0).op('getproperty', 's%d' % i).op('callproperty', 'count', 1))
        t.at('skip%d' % i)
    t.op('returnvoid')
    m.save(out_path(out, 'weak_unread'))


def weak_kinds(out):
    m = Movie(version=15, base='flash.display.MovieClip')
    t = weak_common(m)

    def cyclic(c):
        c.op('newobject', 0).op('coerce_a').set(9).get(9).push('self').get(9).op('setproperty', None).get(9)

    def loose(c):
        c.op('newobject', 0).op('coerce_a').set(9).get(9).push('p').op('newobject', 0).op('setproperty', None).get(9)
    kinds = [('object', lambda c: c.op('newobject', 0)), ('object with a child', loose), ('object in a cycle', cyclic),
             ('array', lambda c: c.op('newarray', 0))]
    kinds += [(x.rpartition('.')[2], lambda c, x=x: new(c, x)) for x in (
        'flash.utils.ByteArray', 'flash.geom.Point', 'flash.events.EventDispatcher', DICT, 'flash.display.Shape',
        'flash.display.Sprite', 'flash.display.MovieClip', 'flash.display.Bitmap', 'flash.text.TextField', 'flash.display.Loader')]
    kinds.append(('BitmapData', lambda c: new(c, BD, 1, 1)))
    for i, (_, k) in enumerate(kinds):
        add_dict(m, 'd%d' % i, k)
    m.iinit.trace('frame: ' + ', '.join(n for n, _ in kinds))
    t.get(0).op('getproperty', 'n').op('convert_s').push(':').op('add').op('coerce_a').set(2)
    for i in range(len(kinds)):
        t.get(2).push(' ').op('add').get(0).get(0).op('getproperty', 'd%d' % i).op('callproperty', 'count', 1)
        t.op('add').op('coerce_a').set(2)
    t.trace(lambda: t.get(2))
    t.get(0).op('getproperty', 'n').push(30).op('iflt', 'quiet')
    t.get(0).push(3000).op('callpropvoid', 'alloc', 1).at('quiet').op('returnvoid')
    m.save(out_path(out, 'weak_kinds'))


def blend_zero(out):
    modes = ['normal', 'multiply', 'screen', 'lighten', 'darken', 'difference', 'add', 'subtract', 'invert',
             'overlay', 'hardlight']
    m = Movie(version=15)
    r = m.method('one', params=3)                      # one(mode, destination, source)

    def bitmap(arg, to):
        new(r, BD, 1, 1, True, lambda: r.get(arg)).op('coerce_a').set(to)
    bitmap(2, 5)
    bitmap(3, 6)
    r.get(5).get(6).push(None).push(None).get(1).op('callpropvoid', 'draw', 4)

    def hexa(push):
        push()
        r.push(16).op('callproperty', 'AS3:toString', 1)
    r.trace(lambda: r.get(1), lambda: hexa(lambda: r.get(2).op('convert_u')), lambda: hexa(lambda: r.get(3).op('convert_u')),
            lambda: hexa(lambda: r.get(5).push(0).push(0).op('callproperty', 'getPixel32', 2))).op('returnvoid')
    c = m.iinit
    pairs = [(0, 0xffeeaa22), (0, 0x80eeaa22), (0, 0x01eeaa22), (0x01ff4080, 0x80eeaa22), (0x80ff4080, 0),
             (0xffff4080, 0), (0xff000000, 0x80eeaa22), (0xffffffff, 0x80eeaa22)]
    for mode in modes:
        for d, s in pairs:
            c.get(0).push(mode).push(float(d)).op('convert_u').push(float(s)).op('convert_u').op('callpropvoid', 'one', 3)
    m.save(out_path(out, 'blend_zero'))


def atom_min(out):
    m = Movie(version=10)
    c = m.iinit
    for v in (-2**31 - 1, -2**31, -2**31 + 1, -2**28 - 1, -2**28, -2**28 + 1, 2**28 - 1, 2**28, 2**31 - 1, 2**31):
        # a numeric sort of [v, 0.5, 1] next to one of [v + 0.5, 0.5, 1]
        for w in (v, v + 0.5):
            c.push(float(w)).push(0.5).push(1).op('newarray', 3).op('coerce_a').set(5)
            c.get(5).push(16).op('callpropvoid', 'AS3:sort', 1)
            c.trace(repr(w), lambda: c.get(5))
        c.push(float(v)).push(1).push(float(v)).push(-1).op('newarray', 4).op('coerce_a').set(5)
        c.trace(repr(v), 'indexed', lambda: c.get(5).push(24).op('callproperty', 'AS3:sort', 1))
    m.save(out_path(out, 'atom_min'))


# state, character, depth, matrix: the test's five records, as they are in the file
UP, OVER, DOWN, HIT = 1, 2, 4, 8
PLAIN, SHIFT = b'\x00', b'\x0f\x62\xc0'
R8, R7, R6, R5, R1 = (UP, 8, 1, PLAIN), (UP, 7, 2, SHIFT), (OVER, 6, 1, SHIFT), (DOWN, 5, 1, SHIFT), (HIT, 1, 1, SHIFT)
BUTTONS = {
    'script_order_corpus': [R8, R7, R6, R5, R1],
    'script_order_reversed': [R1, R5, R6, R7, R8],
    'script_order_one_up': [R7, R6, R5, R1],
    'script_order_swapped': [R8, (UP, 5, 2, SHIFT), R6, (DOWN, 7, 1, SHIFT), R1],
}


def script_order(root, out):
    raw = open(os.path.join(root, 'avm2/simplebutton_childevents_script_order/test.swf'), 'rb').read()
    body = zlib.decompress(raw[8:]) if raw[:1] == b'C' else raw[8:]
    p = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
    head, tags = body[:p], []
    while p < len(body):
        h = struct.unpack_from('<H', body, p)[0]
        p += 2
        n = h & 63
        if n == 63:
            n = struct.unpack_from('<I', body, p)[0]
            p += 4
        tags.append((h >> 6, body[p:p + n]))
        p += n
    for name, recs in BUTTONS.items():
        d = b'\x09\0\0\0\0' + b''.join(struct.pack('<BHH', s, c, z) + mx + b'\x04' for s, c, z, mx in recs) + b'\0'
        if name == 'script_order_corpus':
            assert d == [x for t, x in tags if t == 34][0], 'the control must rebuild the corpus tag'
        new_body = head + b''.join(struct.pack('<HI', t << 6 | 63, len(x)) + x
                                   for t, x in ((t, d if t == 34 else x) for t, x in tags))
        with open(out_path(out, name), 'wb') as f:
            f.write(b'CWS' + raw[3:4] + struct.pack('<I', len(new_body) + 8) + zlib.compress(new_body, 9))


if __name__ == '__main__':
    sys.path.insert(0, os.path.join(sys.argv[1], 'regression', '_lib'))
    from abcasm import Movie
    for build in (timer_stack, weak_unread, weak_kinds, blend_zero, atom_min):
        build(sys.argv[2])
    script_order(sys.argv[1], sys.argv[2])
