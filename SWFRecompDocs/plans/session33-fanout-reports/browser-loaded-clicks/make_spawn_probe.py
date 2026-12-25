"""avm1_loaded_movie_spawn: clips a loaded movie makes on a frame its parent sent it to
(attachMovie, duplicateMovieClip as a function and as a method, createEmptyMovieClip),
and their enterFrame, in a timeline holder (t) and a createEmptyMovieClip holder (h)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from avm1asm import *
from make_mouse_probes import square, trace_this
CLONE = op(0x24)
def names(): return b''.join(trace_concat(n + ' ', get('this.%s' % n), ' ', get('this.%s._x' % n), ' ', get('this.%s.v' % n)) for n in ('a1', 'src', 'c1', 'c2', 'e1'))
def ef(n): return get(n) + push('onEnterFrame') + deffunc1('', [], trace_this(' ef') + push('this') + GETVAR + push('onEnterFrame', NULL) + SETMEM) + SETMEM
def setx(n, x): return get(n) + push('_x', x) + SETMEM + get(n) + push('v', n + '.v') + SETMEM
child = swf(8, square(1, 10, (200, 0, 0)) + sprite(2, [place(1, 1, 'q') + doaction(trace_this(' sym'))]) + export(2, 'sym'),
  [doaction(trace_this(' f1') + STOP),
   place(3, 2, 'src', 20, 20) + doaction(trace_this(' f2') + STOP + callm('this', 'attachMovie', 'sym', 'a1', 10) + setx('a1', 40)
     + push('src', 'c1') + push(16384 + 11) + CLONE + setx('c1', 60) + callm('src', 'duplicateMovieClip', 'c2', 12) + setx('c2', 80)
     + callm('this', 'createEmptyMovieClip', 'e1', 13) + setx('e1', 95) + names() + ef('a1') + ef('c1') + ef('c2') + ef('e1'))], w=100, h=60)
f = {1: place(1, 1, 't') + doaction(callm('_root', 'createEmptyMovieClip', 'h', 5) + get('h') + push('_y', 60) + SETMEM + callm('t', 'loadMovie', 'child.swf') + callm('h', 'loadMovie', 'child.swf')),
     5: doaction(push('p5') + TRACE + callm('t', 'gotoAndStop', 2)), 8: doaction(push('p8') + TRACE + callm('h', 'gotoAndStop', 2)), 12: doaction(push('p12') + TRACE + STOP)}
d = sys.argv[1]
open(d + '/test.swf', 'wb').write(swf(8, sprite(1, [b'']), [f.get(i, b'') for i in range(1, 13)], w=100, h=120)); open(d + '/child.swf', 'wb').write(child)
open(d + '/test.toml', 'w').write('num_frames = 16\n')
