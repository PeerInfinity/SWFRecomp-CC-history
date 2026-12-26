#!/usr/bin/env python3
"""AVM1 mouse cases session 33 left uncaptured. make_probes.py <repo root> <history repo root> <output dir>
Each movie at SWF versions 6, 7, 8, 10 (directory suffix); the root names each mouse step before what it causes.
buttons_*   pairs of 40 px squares that overlap by 20 px, the second on top: buttons with methods, with on(), with both, and against clips
enabled_*   enabled = false on clips with clip events, with methods, with both, and on buttons: alone, and over a clip with methods;
            switched off by its own press or roll handler
menus_*     trackAsMenu together with enabled = false, the button held and dragged across (plays input.json)"""
import json, struct, sys
from pathlib import Path
R, H, O = (Path(a).resolve() for a in sys.argv[1:4])
W = H / 'SWFRecompDocs/plans/session33-fanout-reports/w7-event-order/make_probes.py'
src = W.read_text().replace('ROOT = pathlib.Path(__file__).resolve().parents[4]', 'ROOT = pathlib.Path(%r)' % str(R)).split('\ndef main(out)')[0]
exec(compile(src, str(W), 'exec'))


def bare(bid, shape):
    """DefineButton2 without actions"""
    return A.tag(34, struct.pack('<HBH', bid, 0, 0) + bytes([0x0F]) + struct.pack('<HH', shape, 1) + b'\0\0' + b'\0')


BASE = A.define_shape_rect(1, 40, 40) + A.define_sprite(2, [place(1, 1)])
OUT = (290, 290)


def drag(*p):
    return [('m',) + p[0], ('d',) + p[0]] + [('m',) + t for t in p[1:]] + [('u',) + p[-1], ('m',) + OUT]


def finish(lib, tl, s, seq):
    seq = pointer(seq)
    return lib, [tl + A.do_action(s + A.trace_str('ready') + A.STOP)], 4 + len(seq), steps_of(seq)


def buttons():
    lib = BASE + bare(5, 1) + b''.join(button(6 + i, 1, n) for i, n in enumerate(('a2', 'b2', 'x3', 'x4', 'x5')))
    # (lower, upper): character, has methods
    pairs = [(('a1', 5, 1), ('b1', 5, 1)), (('a2', 6, 1), ('b2', 7, 1)), (('x3', 8, 0), ('b3', 5, 1)),
             (('a4', 5, 1), ('x4', 9, 0)), (('a5', 5, 1), ('b5', 2, 1)), (('a6', 2, 1), ('b6', 5, 1)), (('a7', 5, 1), ('b7', 5, 0))]
    tl, s, seq, d = b'', steps_said(), [], 1
    for i, pr in enumerate(pairs):
        x, y = 20 + 90 * (i % 3), 20 + 80 * (i // 3)
        for k, (n, c, m) in enumerate(pr):
            tl += place(d, c, n, tx=x + 20 * k, ty=y)
            s += methods(n) if m else b''
            d += 1
        lo, mid, hi = (x + 10, y + 20), (x + 30, y + 20), (x + 50, y + 20)
        seq += [('m',) + t for t in (OUT, lo, mid, hi, mid, lo, OUT)]
        for t in (lo, mid, hi):
            seq += drag(t)
        seq += drag(lo, mid) + drag(lo, hi) + drag(mid, lo) + drag(hi, mid) + drag(OUT, mid)
    return finish(lib, tl, s, seq)


def off(n, v=False):
    return put(R(*n.split('.')), enabled=v)


def enabled():
    lib = BASE + bare(5, 1) + button(6, 1, 'b2') + button(7, 1, 'b3')
    tl, s, seq = b'', steps_said(), []
    at = lambda i: (15 + 55 * (i % 5), 15 + 55 * (i // 5))
    # name, character, clip events, methods, under it a clip with methods
    items = [('e1', 2, 1, 0, 0), ('e2', 2, 1, 1, 0), ('e3', 2, 0, 1, 0), ('b1', 5, 0, 1, 0), ('b2', 6, 0, 1, 0),
             ('f1', 2, 1, 0, 1), ('f2', 2, 1, 1, 1), ('f3', 2, 0, 1, 1), ('f4', 5, 0, 1, 1), ('b3', 7, 0, 0, 1)]
    for i, (n, c, ev, me, un) in enumerate(items):
        x, y = at(i)
        if un:
            tl += place(1 + 2 * i, 2, 'u' + n, tx=x, ty=y)
            s += methods('u' + n)
        tl += place(2 + 2 * i, c, n, tx=x, ty=y, events=say(n) if ev else None)
        s += (methods(n) if me else b'') + off(n)
        p, q = (x + 20, y + 20), (x + 20, y + 48)
        seq += [('m',) + p, ('m',) + OUT] + drag(p) + drag(p, q)
    # switched off while the mouse is on it or holds it: by onPress, by onRollOver, by the press and rollOver clip events
    P4 = ('onPress', 'onRollOver')
    for i, w in enumerate(P4):
        n, (x, y) = 'h%d' % i, at(10 + i)
        tl += place(40 + i, 2, n, tx=x, ty=y)
        s += methods(n) + set_member(R(n), w, fn(A.trace_str('  %s.%s off' % (n, w)) + off(n)))
    for i, w in enumerate(('press', 'rollOver')):
        n, (x, y) = 'k%d' % i, at(12 + i)
        ev = [(f, b + (off(n) if f == {'press': 0x400, 'rollOver': 0x2000}[w] else b'')) for f, b in say(n)]
        tl += place(42 + i, 2, n, tx=x, ty=y, events=ev)
        s += methods(n)
    back = b''.join(off(n, True) for n in ('h0', 'h1', 'k0', 'k1'))
    s += set_member(ROOTV, 'onMouseMove', fn(trace_expr('move ', ROOTV + push('_xmouse') + A.GET_MEMBER, ' ', ROOTV + push('_ymouse') + A.GET_MEMBER)
                    + ROOTV + push('_xmouse') + A.GET_MEMBER + push(OUT[0]) + A.EQUALS2 + b'\x12' + A.if_(len(back) + len(A.trace_str('  all on'))) + A.trace_str('  all on') + back))
    for i in range(4):
        x, y = at(10 + i)
        p, q = (x + 20, y + 20), (x + 20, y + 48)
        seq += [('m',) + p, ('m',) + q, ('m',) + OUT] + drag(p) + drag(p, q) + drag(p, q, p)
    # a parent switched off, a child with methods; and the other way round
    lib += A.define_sprite(10, [place(1, 2, 'in')])
    for i, (n, c) in enumerate((('p1', 'p1'), ('p2', 'p2.in'))):
        x, y = at(15 + i)
        tl += place(50 + i, 10, n, tx=x, ty=y)
        s += methods(n + '.in') + (methods(n) if i else b'') + off(c)
        seq += [('m', x + 20, y + 20), ('m',) + OUT] + drag((x + 20, y + 20))
    return finish(lib, tl, s, seq)


def menus():
    lib = BASE + button(6, 1, 'mb', 1) + button(7, 1, 'mo', 1) + button(8, 1, 'push') + bare(5, 1)
    tl, s, seq = b'', steps_said(), []
    # name, character, clip events, methods, trackAsMenu, enabled
    items = [('c1', 2, 0, 1, 1, 1), ('c2', 2, 0, 1, 1, 0), ('e1', 2, 1, 0, 1, 1), ('e2', 2, 1, 0, 1, 0), ('ce', 2, 1, 1, 1, 0),
             ('mb', 6, 0, 1, None, 1), ('mo', 7, 0, 1, None, 0), ('bb', 5, 0, 1, 1, 0), ('push', 8, 0, 1, None, 1), ('c3', 2, 0, 1, None, 0)]
    c = {}
    for i, (n, ch, ev, me, tr, en) in enumerate(items):
        x, y = 10 + 56 * (i % 5), 20 + 80 * (i // 5)
        c[n] = (x + 20, y + 20)
        tl += place(1 + i, ch, n, tx=x, ty=y, events=say(n) if ev else None)
        s += (methods(n) if me else b'') + (put(R(n), trackAsMenu=True) if tr else b'') + (b'' if en else off(n))
    G = {n: (p[0], p[1] + 30) for n, p in c.items()}
    a, b = [i[0] for i in items[:5]], [i[0] for i in items[5:]]
    for start in (OUT, c['c1'], c['c2'], c['e1'], c['e2'], c['mb'], c['mo'], c['push'], c['c3']):
        for row in (a, b):
            path_ = [c[n] for n in row if c[n] != start]
            seq += drag(start, *path_, OUT)
        for n in ('c2', 'e2', 'mo', 'ce'):
            if c[n] != start:
                seq += drag(start, c[n])
    return finish(lib, tl, s, seq)


for name, build in (('buttons', buttons), ('enabled', enabled), ('menus', menus)):
    prefix, frames, ticks, steps = build()
    print(name, ticks)
    for v in (6, 7, 8, 10):
        d = O / ('%s_v%d' % (name, v))
        d.mkdir(parents=True, exist_ok=True)
        A.swf_file(d / 'test.swf', frames, w=300, h=300, prefix=prefix, version=v)
        (d / 'input.json').write_text(json.dumps(steps, indent=0) + '\n')
        (d / 'test.toml').write_text('num_ticks = %d\n' % ticks)
        (d / 'output.txt').touch()
