#!/usr/bin/env python3
"""AVM1 probes for a Flash capture (trace, direct, Linux).

load_order    enterFrame order after loads into: a createEmptyMovieClip clip (h),
              a clip of the timeline (t), a MovieClipLoader target (m), with a clip
              made after the loads (n), then a second load into h.
goto_in_queue h.gotoAndStop(2) on a loaded movie from the first of two root
              DoActions, and from the frame script of a sprite, with a script, an
              onUnload and an attached clip still waiting.
goto_unloads  gotos forward and back on a loaded movie while removals of the parent's
              and of its own clips wait for their unload handlers; one handler issues
              a goto itself.
load_ticks    the tick in which a loadMovie and a loadClip of one script run, in both
              orders.
goto_from_loaded  a clip of one loaded movie removes a clip with an unload handler, then
              moves another loaded movie, while both movies' frames are due.

Usage: make_variant_probes.py PROBEDIR OUTDIR
PROBEDIR = session33-fanout-reports/browser-loaded-clicks (make_mouse_probes.py, avm1asm.py)
"""
import os
import sys
sys.path.insert(0, sys.argv[1])
sys.argv, DEST = sys.argv[:1], sys.argv[2]
from make_mouse_probes import *  # noqa


def tr(s):
    return push(s) + TRACE


def ef(p):
    return get(p) + push('onEnterFrame') + deffunc1('', [], trace_this(' ef')) + SETMEM


def save(name, movie, child, n):
    d = os.path.join(DEST, name)
    os.makedirs(d, exist_ok=True)
    open(d + '/test.swf', 'wb').write(movie)
    open(d + '/child.swf', 'wb').write(child)
    open(d + '/test.toml', 'w').write('num_frames = %d\n' % n)


empty = lambda n, d: callm('_root', 'createEmptyMovieClip', n, d)
load = lambda n: callm(n, 'loadMovie', 'child.swf')
all_ef = b''.join(ef(p) for p in 'tuhemn')
f = [b''] * 20
f[0] = (place(1, 1, 't') + place(2, 1, 'u')
        + doaction(empty('h', 5) + empty('e', 6) + empty('m', 7) + load('h')))
f[3] = doaction(load('t') + push('l') + push(0, 'MovieClipLoader') + NEWOBJ + SETVAR
                + get('m') + push('child.swf') + push(2) + get('l') + push('loadClip') + CALLM + POP)
f[8] = doaction(empty('n', 9) + all_ef + tr('set'))
f[10] = doaction(tr('reload h') + load('h'))
f[14] = doaction(all_ef + tr('set again'))
f[16] = doaction(tr('end') + STOP)
save('load_order', swf(8, sprite(1, [b'']), f[:17]),
     swf(8, b'', [doaction(trace_this(' c1') + STOP)], w=50, h=50), 19)

child = swf(8, b'', [doaction(trace_this(' c1') + STOP), doaction(trace_this(' c2') + STOP),
                     doaction(trace_this(' c3') + STOP)], w=50, h=50)
g = [b''] * 14
defs = (sprite(1, [b'', doaction(trace_this(' s2') + callm('_root.h', 'gotoAndStop', 3)
                                 + trace_this(' s2 end') + STOP)])
        + sprite(2, [doaction(trace_this(' attached'))]) + export(2, 'A'))
g[0] = doaction(empty('h', 5) + empty('x', 6) + load('h')
                + get('x') + push('onUnload') + deffunc1('', [], trace_this(' unload')) + SETMEM)
g[5] = (doaction(tr('A') + callm('x', 'removeMovieClip') + callm('_root', 'attachMovie', 'A', 'y', 8)
                 + callm('h', 'gotoAndStop', 2) + tr('A end'))
        + doaction(tr('B')))
g[7] = place(1, 1, 's')
g[8] = (doaction(get('_root') + push('onEnterFrame') + deffunc1('', [], tr('root ef')) + SETMEM + tr('r9')))
g[9] = doaction(tr('r10') + get('_root') + push('onEnterFrame') + push(UNDEF) + SETMEM)
g[11] = doaction(tr('end') + STOP)
save('goto_in_queue', swf(8, defs, g[:12]), child, 14)

import struct  # noqa: E402


def place_unload(depth, cid, name):
    """PlaceObject2 with onClipEvent(unload)."""
    act = trace_this(' unload event') + b'\0'
    return tag(26, bytes([0x02 | 0x20 | 0x80]) + struct.pack('<HH', depth, cid) + name.encode() + b'\0'
               + struct.pack('<HIII', 0, 4, 4, len(act)) + act + struct.pack('<I', 0))


def remove(depth):
    return tag(28, struct.pack('<H', depth))


def on_unload(p, more=b''):
    return get(p) + push('onUnload') + deffunc1('', [], trace_this(' onUnload') + more) + SETMEM


goto = lambda n, k: callm(n, 'gotoAndStop', k)
two = sprite(2, [place(1, 1, 'in')])
child = swf(8, sprite(1, [b'']) + two, [
    place_unload(1, 2, 'a') + place(2, 2, 'b') + doaction(trace_this(' c1') + STOP),
    remove(1) + doaction(trace_this(' c2') + STOP),
    place_unload(1, 1, 'a') + remove(2) + doaction(trace_this(' c3') + STOP),
    place(2, 1, 'b') + doaction(trace_this(' c4') + STOP)], w=50, h=50)
u = [b''] * 20
u[0] = (place_unload(1, 2, 'x') + place(2, 2, 'y') + doaction(empty('h', 5) + empty('g', 6) + load('h') + load('g')))
u[4] = doaction(on_unload('y') + on_unload('y.in') + on_unload('h.b') + on_unload('h.b.in') + on_unload('h.a.in'))
u[5] = remove(1) + remove(2) + doaction(
    tr('A') + goto('h', 3) + tr('A1') + goto('h', 1) + tr('A2') + on_unload('h.b') + goto('h', 4) + tr('A3')) + doaction(tr('B'))
u[7] = place(3, 2, 'z') + doaction(on_unload('z', goto('_root.g', 3) + tr('in z')) + on_unload('h') + on_unload('g.b'))
u[8] = remove(3) + doaction(tr('C') + goto('h', 1) + callm('h', 'removeMovieClip') + goto('g', 2) + tr('C1')) + doaction(tr('D'))
u[10] = place(3, 2, 'z') + doaction(tr('E') + goto('g', 4) + callm('g', 'unloadMovie') + goto('g', 1) + tr('E1'))
u[12] = doaction(tr('end') + STOP)
save('goto_unloads', swf(8, sprite(1, [b'']) + two, u[:13]), child, 16)

both = {'direct': load('t'), 'clip': get('m') + push('child.swf') + push(2) + get('l') + push('loadClip') + CALLM + POP}
k = [doaction(tr('p%d' % (i + 1))) for i in range(18)]
k[0] = doaction(empty('t', 5) + empty('m', 6) + push('l') + push(0, 'MovieClipLoader') + NEWOBJ + SETVAR + tr('p1'))
k[3] = doaction(both['direct'] + both['clip'] + tr('p4'))
k[9] = doaction(both['clip'] + both['direct'] + tr('p10'))
k[16] = doaction(tr('end') + STOP)
save('load_ticks', swf(8, b'', k[:17]), swf(8, b'', [doaction(trace_this(' c1') + STOP)], w=50, h=50), 18)

inner = sprite(1, [b'', doaction(
    trace_this(' s') + on_unload('_parent.v') + callm('_parent.v', 'removeMovieClip')
    + goto('_root.g', 3) + on_unload('_root.w') + callm('_root.w', 'removeMovieClip')
    + goto('_root.g', 1) + trace_this(' s end') + STOP)])
mov = swf(8, inner + sprite(2, [b'']), [
    doaction(trace_this(' c1') + callm('this', 'createEmptyMovieClip', 'v', 9)),
    doaction(trace_this(' c2')),
    place(1, 1, 's') + doaction(trace_this(' c3')),
    doaction(trace_this(' c4')), doaction(trace_this(' c5') + STOP)], w=50, h=50)
q = [b''] * 14
q[0] = doaction(empty('h', 5) + empty('g', 6) + empty('w', 7) + load('h') + load('g'))
q[11] = doaction(tr('end') + STOP)
save('goto_from_loaded', swf(8, b'', q[:12]), mov, 13)
