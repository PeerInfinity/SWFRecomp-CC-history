#!/usr/bin/env python3
"""Two AVM1 probes for a Flash capture (trace, direct, Linux).

load_order    enterFrame order after loads into: a createEmptyMovieClip clip (h),
              a clip of the timeline (t), a MovieClipLoader target (m), with a clip
              made after the loads (n), then a second load into h.
goto_in_queue h.gotoAndStop(2) on a loaded movie from the first of two root
              DoActions, and from the frame script of a sprite, with a script, an
              onUnload and an attached clip still waiting.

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
