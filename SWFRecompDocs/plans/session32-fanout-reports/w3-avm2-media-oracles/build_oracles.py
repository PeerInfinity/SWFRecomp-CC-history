#!/usr/bin/env python3
"""Flash probes for w3-avm2-media (hand-assembled AVM2 SWFs, SWF 15). Usage, from the repo root:

    python3 build_oracles.py ruffle-tests/tests/swfs OUT

Each OUT/<name>/ gets test.swf, and the .flv it plays. Needs the downloaded avm2 suite. 30 fps unless the
name says otherwise.

ns_seek        AVM2 NetStream: seek() while playing (forward, back, to 0), while paused, and resume()
ns_close       play(null), resume() after it, a seek past the end while playing, seek(0) after that,
               close(), seek() and play() on the closed stream, dispose() and play() after it
ns_paused_end  a seek past the end while paused, resume(), then togglePause()
ns_end         a stream that ends by itself, seek(0) in its Play.Stop, seek(1) after the second end
weak_second_{10,30,60}  weak keys: BitmapData (made at frame 0 and at 1.5 s), a bound method's owner, a
               function, an object in a two-object cycle, a dispatcher that listens to itself. Nothing is
               allocated by the script. Does a BitmapData key go after one second, whatever the rate?
lex_call       the callproplex instruction on a method, and on a function in a slot:
               what is `this` in each?
drop_target    the corpus test avm2/sprite_dropTarget, with a script before its own that traces "ready", and
               its input.json: run it with --mouse --type-after ready
"""
import os
import shutil
import struct
import sys
import zlib

root, out_dir = sys.argv[1:3]
sys.path.insert(0, os.path.join(root, 'regression/_lib'))
from abcasm import Movie, u30  # noqa: E402

VIDEO = os.path.join(root, 'avm2/netstream_seek_flv/test_video.flv')
SQUARE = os.path.join(root, 'regression/avm1_netstream_seek/square.flv')


def place(name, flv=None):
    d = os.path.join(out_dir, name)
    os.makedirs(d, exist_ok=True)
    if flv:
        shutil.copyfile(flv, os.path.join(d, os.path.basename(flv)))
    print(name)
    return os.path.join(d, 'test.swf')


def new(c, cls, *args):
    c.op('findpropstrict', cls)
    for a in args:
        a() if callable(a) else c.push(a)
    return c.op('constructprop', cls, len(args))


def line(c, *parts):
    """trace('f' + n + ' ' + parts + ' time=' + ns.time + ' buf=' + ns.bufferLength)"""
    def text():
        c.push('f').get(0).op('getproperty', 'n').op('add').push(' ').op('add')
        for p in parts:
            p() if callable(p) else c.push(p)
            c.op('add')
        for label, prop in ((' time=', 'time'), (' buf=', 'bufferLength')):
            c.push(label).op('add').get(0).op('getproperty', 'ns').op('getproperty', prop).op('add')
    return c.trace(text)


def call(c, method, *args):
    shown = f"{method}({', '.join(map(str, args))})"
    line(c, shown)
    c.get(0).op('getproperty', 'ns')
    for a in args:
        c.push(a)
    c.op('callpropvoid', method, len(args))
    line(c, 'after ' + shown)


def stream(name, flv, steps, frames, on_stop=None):
    m = Movie(version=15, base='flash.display.MovieClip')
    for s, t in (('nc', None), ('ns', None), ('n', 'int'), ('stops', 'int')):
        m.slot(s, t)
    f = m.method('status', params=1)
    info = lambda k: (lambda: f.get(1).op('getproperty', 'info').op('getproperty', k))     # noqa: E731
    line(f, info('code'), ' ', info('level'), ' [', info('description'), ']')
    if on_stop:
        info('code')()
        f.push('NetStream.Play.Stop').op('ifne', 'out')
        f.get(0).get(0).op('getproperty', 'stops').op('increment_i').op('setproperty', 'stops')
        f.get(0).op('getproperty', 'stops').push(1).op('ifne', 'out')
        on_stop(f)
        f.at('out')
    f.op('returnvoid')
    f = m.method('onMetaData', params=1)
    line(f, 'onMetaData').op('returnvoid')
    t = m.method('tick', params=1)
    t.get(0).get(0).op('getproperty', 'n').op('increment_i').op('setproperty', 'n')
    for i, (frame, do) in enumerate(steps + [(frames, lambda c: c.trace('done'))]):
        t.get(0).op('getproperty', 'n').push(frame).op('ifne', 's%d' % i)
        do(t)
        t.at('s%d' % i)
    t.op('returnvoid')
    c = m.iinit
    c.get(0)
    new(c, 'flash.net.NetConnection').op('setproperty', 'nc')
    c.get(0).op('getproperty', 'nc').push(None).op('callpropvoid', 'connect', 1)
    c.get(0)
    new(c, 'flash.net.NetStream', lambda: c.get(0).op('getproperty', 'nc')).op('setproperty', 'ns')
    c.get(0).op('getproperty', 'ns').get(0).op('setproperty', 'client')
    c.get(0).op('getproperty', 'ns').push('netStatus').get(0).op('getproperty', 'status')
    c.op('callpropvoid', 'addEventListener', 2)
    c.get(0).push('enterFrame').get(0).op('getproperty', 'tick').op('callpropvoid', 'addEventListener', 2)
    call(c, 'play', os.path.basename(flv))
    m.save(place(name, flv))


def do(method, *args):
    return lambda c: call(c, method, *args)


def look(c):
    line(c, 'next')


F = os.path.basename(VIDEO)
stream('ns_seek', VIDEO, [
    (15, do('seek', 0.5)), (16, look), (30, do('seek', 1.5)), (31, look), (45, do('seek', 0.5)), (46, look),
    (60, do('seek', 0)), (61, look), (75, do('pause')), (77, do('seek', 2)), (78, look), (90, do('resume')),
    (91, look)], 105)
stream('ns_close', VIDEO, [
    (15, do('play', None)), (20, look), (25, do('resume')), (30, look), (40, do('play', F)),
    (60, do('seek', 99)), (62, look), (75, do('seek', 0)), (77, look), (90, do('close')), (92, look),
    (95, do('seek', 0)), (97, look), (105, do('play', F)), (120, do('dispose')), (122, look),
    (125, do('play', F)), (135, look)], 150)
stream('ns_paused_end', VIDEO, [
    (15, do('pause')), (20, do('seek', 99)), (22, look), (35, do('resume')), (37, look), (50, do('togglePause')),
    (52, look), (60, do('togglePause')), (62, look)], 80)
if os.path.exists(SQUARE):
    stream('ns_end', SQUARE, [(250, do('seek', 1)), (252, look)], 270, on_stop=do('seek', 0))


def weak_second(rate):
    m = Movie(version=15, base='flash.display.MovieClip')
    f = m.method('count', params=1)                    # count(dictionary)
    f.push(0).set(2).get(1).set(4).push(0).set(3).op('jump', 'test').loop('loop')
    f.get(2).op('increment_i').op('convert_i').set(2)
    f.at('test').op('hasnext2', 4, 3).op('iftrue', 'loop').op('kill', 4).get(2).op('returnvalue')
    m.slot('n', 'int')

    def bitmap(c):
        new(c, 'flash.display.BitmapData', 1, 1)

    def owner(c):                                      # o.hasOwnProperty read, not kept
        c.op('newobject', 0).op('coerce_a').set(9).get(9).op('getproperty', 'AS3:hasOwnProperty').op('pop').get(9)

    def function(c):
        g = m.code()
        g.op('returnvoid')
        c.op('newfunction', g.index)

    def pair(c):
        c.op('newobject', 0).op('coerce_a').set(9).op('newobject', 0).op('coerce_a').set(8)
        c.get(9).push('p').get(8).op('setproperty', None).get(8).push('p').get(9).op('setproperty', None).get(9)

    def self_listener(c):
        new(c, 'flash.events.EventDispatcher').op('coerce_a').set(9).get(9).push('x')
        c.get(9).op('getproperty', 'dispatchEvent').op('callpropvoid', 'addEventListener', 2).get(9)
    kinds = [('BitmapData', bitmap), ("a method's owner", owner), ('function', function),
             ('two objects in a cycle', pair), ('dispatcher that listens to itself', self_listener)]

    def add(c, name, key):
        m.slot(name)
        c.get(0)
        new(c, 'flash.utils.Dictionary', True).op('setproperty', name)
        c.get(0).op('getproperty', name)
        key(c)
        c.push(1).op('setproperty', None)
    c = m.iinit
    c.trace('rate %d; frame: %s, late BitmapData' % (rate, ', '.join(k for k, _ in kinds)))
    for i, (_, k) in enumerate(kinds):
        add(c, 'd%d' % i, k)
    c.get(0).push('enterFrame').get(0).op('getproperty', 'tick').op('callpropvoid', 'addEventListener', 2)
    t = m.method('tick', params=1)
    t.get(0).get(0).op('getproperty', 'n').op('increment_i').op('setproperty', 'n')
    t.get(0).op('getproperty', 'n').push(rate * 3 // 2).op('ifne', 'early')
    add(t, 'late', bitmap)
    t.op('returnvoid').at('early')
    t.get(0).op('getproperty', 'n').push(':').op('add').op('coerce_a').set(2)
    for i in range(len(kinds)):
        t.get(2).push(' ').op('add').get(0).get(0).op('getproperty', 'd%d' % i).op('callproperty', 'count', 1)
        t.op('add').op('coerce_a').set(2)
    t.get(0).op('getproperty', 'late').op('iffalse', 'print')
    t.get(2).push(' ').op('add').get(0).get(0).op('getproperty', 'late').op('callproperty', 'count', 1)
    t.op('add').op('coerce_a').set(2)
    t.at('print').trace(lambda: t.get(2)).op('returnvoid')
    m.save(place('weak_second_%d' % rate), rate=rate)


for r in (10, 30, 60):
    weak_second(r)


def lex_call():
    m = Movie(version=15, base='flash.display.MovieClip')
    m.slot('f')
    f = m.method('method', params=1)
    f.trace('method', lambda: f.get(1), lambda: f.get(0)).op('returnvoid')
    g = m.code(params=1)
    g.trace('function', lambda: g.get(1), lambda: g.get(0)).op('returnvoid')
    c = m.iinit
    c.get(0).op('newfunction', g.index).op('setproperty', 'f')
    for name in ('method', 'f'):
        c.get(0).push(name)
        c.b.append(0x4C)                               # callproplex
        c.b += m.mn(name) + u30(1)
        c.op('pop')
    c.trace('done')
    m.save(place('lex_call'))


lex_call()


def tags(body):
    """(code, start, end) of each tag."""
    at = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
    while at < len(body):
        head, = struct.unpack_from('<H', body, at)
        size, start = head & 63, at
        at += 2
        if size == 63:
            size, = struct.unpack_from('<I', body, at)
            at += 4
        at += size
        yield head >> 6, start, at


def drop_target():
    source = os.path.join(root, 'avm2/sprite_dropTarget')
    data = open(os.path.join(source, 'test.swf'), 'rb').read()
    body = zlib.decompress(data[8:]) if data[:1] == b'C' else data[8:]
    m = Movie(version=data[3], base='Object', name='Ready')
    m.cinit.trace('ready')
    path = place('drop_target')
    m.save(path)
    ready = open(path, 'rb').read()
    ready = zlib.decompress(ready[8:]) if ready[:1] == b'C' else ready[8:]
    abc = next(ready[a:b] for code, a, b in tags(ready) if code == 82)
    head = 6 if abc[0] & 63 == 63 else 2
    abc = abc[:head] + bytes(4) + abc[head + 4:]            # not lazy: its script runs when it is loaded
    end = next(b for code, a, b in tags(body) if code == 82)
    body = body[:end] + abc + body[end:]
    open(path, 'wb').write(b'FWS' + data[3:4] + struct.pack('<I', len(body) + 8) + body)
    shutil.copyfile(os.path.join(source, 'input.json'), os.path.join(out_dir, 'drop_target/input.json'))


drop_target()
