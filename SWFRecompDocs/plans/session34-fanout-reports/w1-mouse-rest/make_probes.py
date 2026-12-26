#!/usr/bin/env python3
"""What the captures of enabled_* leave open. make_probes.py <repo root> <history repo root> <output dir>
w1_mouse_switch: `enabled` switched while the mouse is on, or holds, a clip with clip events, one with methods, a button.
  s*  switched off by the FIRST handler of an event (on(...) or clip event): does the method of that event still run?
  r*  switched off and on again under a mouse that does not leave (by the onMouseDown and onMouseUp of the root):
      entered anew? left with rollOut?
  t*  no menu, switched off by its own press: is a menu entered while the button is still held?  (plays input.json)"""
import json, sys
from pathlib import Path
R_, H, O = (Path(a).resolve() for a in sys.argv[1:4])
W = H / 'SWFRecompDocs/plans/session33-fanout-reports/w7-event-order/make_probes.py'
src = W.read_text().replace('ROOT = pathlib.Path(__file__).resolve().parents[4]', 'ROOT = pathlib.Path(%r)' % str(R_)).split('\ndef main(out)')[0]
exec(compile(src, str(W), 'exec'))
OUT = (290, 290)
FLAGS = {'press': 0x400, 'release': 0x800, 'releaseOutside': 0x1000, 'rollOver': 0x2000, 'rollOut': 0x4000, 'dragOut': 0x10000}
CONDS = {'rollOver': 1, 'rollOut': 2, 'press': 4, 'release': 8, 'dragOut': 0x10, 'releaseOutside': 0x40}


def off(n, v=False):
    return put(R(n), enabled=v)


def clip_off(n, w):
    return [(f, b + (off(n) if f == FLAGS[w] else b'')) for f, b in say(n)]


def switch():
    lib = A.define_shape_rect(1, 40, 40) + A.define_sprite(2, [place(1, 1)])
    tl, s, seq, d, bid = b'', b'', [], 1, 10
    at = lambda i: (10 + 56 * (i % 5), 10 + 70 * (i // 5))
    names = []
    i = 0
    for w in ('press', 'release', 'rollOut', 'dragOut', 'releaseOutside'):
        n = 's_%s' % w
        x, y = at(i)
        tl += place(d, 2, n, tx=x, ty=y, events=clip_off(n, w))
        s += methods(n)
        names.append(n)
        p, q = (x + 20, y + 20), (x + 20, y + 50)
        seq += [('m',) + p, ('m',) + q, ('m',) + OUT, ('m',) + p, ('d',) + p, ('u',) + p, ('m',) + OUT,
                ('m',) + p, ('d',) + p, ('m',) + q, ('u',) + q, ('m',) + OUT]
        d += 1; i += 1
    for w in ('press', 'release', 'rollOut', 'dragOut', 'releaseOutside'):
        n = 'b_%s' % w
        x, y = at(i)
        lib += button(bid, 1, n, more=[(CONDS[w], w + ' off')])
        # the last action of the button switches it off
        tl += place(d, bid, n, tx=x, ty=y)
        s += methods(n)
        names.append(n)
        p, q = (x + 20, y + 20), (x + 20, y + 50)
        seq += [('m',) + p, ('m',) + q, ('m',) + OUT, ('m',) + p, ('d',) + p, ('u',) + p, ('m',) + OUT,
                ('m',) + p, ('d',) + p, ('m',) + q, ('u',) + q, ('m',) + OUT]
        d += 1; i += 1; bid += 1
    # r*: Mouse steps switch it: down on another spot is not possible without leaving, so the moves count: the third digit of x
    lib += button(bid, 1, 'r2')
    for k, (n, c, ev) in enumerate((('r0', 2, 1), ('r1', 2, 0), ('r2', bid, 0))):
        x, y = at(i)
        tl += place(d, c, n, tx=x, ty=y, events=say(n) if ev else None)
        s += methods(n)
        p, q, t = (x + 10, y + 20), (x + 20, y + 20), (x + 30, y + 20)
        names.append(n)
        seq += [('m',) + p, ('m',) + q, ('m',) + t, ('m',) + OUT,          # off at q, on at t
                ('m',) + p, ('m',) + q, ('m',) + t, ('d',) + t, ('u',) + t, ('m',) + OUT,
                ('m',) + q, ('m',) + t, ('m',) + OUT]                       # off as it is entered, on at t
        d += 1; i += 1
    x, y = at(i)
    tl += place(d, 2, 't0', tx=x, ty=y)
    s += methods('t0') + set_member(R('t0'), 'onPress', fn(A.trace_str('  t0.onPress off') + off('t0')))
    x2, y2 = at(i + 1)
    tl += place(d + 1, 2, 'm0', tx=x2, ty=y2)
    s += methods('m0') + put(R('m0'), trackAsMenu=True)
    names.append('t0')
    p, q = (x + 20, y + 20), (x2 + 20, y2 + 20)
    seq += [('m',) + p, ('d',) + p, ('m',) + q, ('u',) + q, ('m',) + OUT]
    # steps: named, then x 290 switches all on; the x of q switches r* off, that of t on
    mx = ROOTV + push('_xmouse') + A.GET_MEMBER
    my = ROOTV + push('_ymouse') + A.GET_MEMBER

    def when(v, px, body):
        return v + push(px) + A.EQUALS2 + b'\x12' + A.if_(len(body)) + body
    pos = lambda w: trace_expr(w + ' ', mx, ' ', my)
    move = pos('move') + when(mx, 290, A.trace_str('  all on') + b''.join(off(n, True) for n in names))
    for k, n in enumerate(('r0', 'r1', 'r2')):
        rx, ry = at(10 + k)
        move += when(mx, rx + 20, when(my, ry + 20, A.trace_str('  %s off' % n) + off(n)))
        move += when(mx, rx + 30, when(my, ry + 20, A.trace_str('  %s on' % n) + off(n, True)))
    s = set_member(ROOTV, 'onMouseMove', fn(move)) + set_member(ROOTV, 'onMouseDown', fn(pos('down'))) + set_member(ROOTV, 'onMouseUp', fn(pos('up'))) + s
    seq = pointer(seq)
    return lib, [tl + A.do_action(s + A.trace_str('ready') + A.STOP)], 4 + len(seq), steps_of(seq)


# a button whose action w also switches it off
_button = button


def button(bid, shape, label, menu=0, more=()):
    if not more:
        return _button(bid, shape, label, menu)
    w = more[0][1].split()[0]
    conds = [(1, 'rollOver'), (2, 'rollOut'), (4, 'press'), (8, 'release'), (0x10, 'dragOut'), (0x20, 'dragOver'), (0x40, 'releaseOutside')]
    acts = b''
    for i, (f, v) in enumerate(conds):
        b = struct.pack('<H', f) + trace_expr('  %s on(%s)' % (label, v)) + (off(label) if v == w else b'') + b'\0'
        acts += struct.pack('<H', 0 if i == len(conds) - 1 else 2 + len(b)) + b
    recs = bytes([0x0F]) + struct.pack('<HH', shape, 1) + b'\0\0' + b'\0'
    return A.tag(34, struct.pack('<HBH', bid, menu, 2 + len(recs)) + recs + acts)


lib, frames, ticks, steps = switch()
d = O / 'w1_mouse_switch'
d.mkdir(parents=True, exist_ok=True)
A.swf_file(d / 'test.swf', frames, w=300, h=300, prefix=lib, version=8)
(d / 'input.json').write_text(json.dumps(steps, indent=0) + '\n')
(d / 'test.toml').write_text('num_ticks = %d\n' % ticks)
(d / 'output.txt').touch()
print(ticks)
