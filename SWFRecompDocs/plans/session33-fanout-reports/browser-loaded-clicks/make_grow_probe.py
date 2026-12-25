#!/usr/bin/env python3
"""avm1_list_growth_queued_constructor: clips of a registered class whose
constructors are still queued when a placement at a high depth makes the
display list grow: on the root (list of 1024) and inside a clip (list of 64).
Usage: make_grow_probe.py <outdir>"""
import sys, os
from make_mouse_probes import *
GOTO = lambda n: op(0x81, struct.pack('<H', n))
def show(p): return trace_concat(p + ' ', get(p + '._currentframe'), ' ', get(p + '._x'), ' ', get(p + '._alpha'), ' ', get(p + '.tag'), ' ', get(p + '._width'))
cls = (push('Reg_') + deffunc1('', [], trace_this(' ctor') + setp('this', '_x', 50) + setp('this', '_alpha', 50) + setp('this', 'tag', 'made') + callm('this', 'gotoAndStop', 2)) + SETVAR
   + get('Reg_') + push('prototype') + push(0, 'MovieClip') + NEWOBJ + SETMEM
   + get('Reg_') + push('Reg') + push(2) + get('Object') + push('registerClass') + CALLM + POP)
defs = (square(1, 40, (255,0,0)) + square(2, 20, (0,0,255))
   + sprite(20, [plain(1, 1) + doaction(trace_this(' f1')), plain(2, 2, 50, 0) + doaction(trace_this(' f2')), doaction(trace_this(' f3'))]) + export(20, 'Reg')
   + sprite(21, [plain(1, 2)])
   + sprite(22, [place(1, 20, 'in1') + place(2, 20, 'in2') + place(300, 21, 'far') + doaction(trace_this(' f1') + STOP)]))
f = [doaction(cls + push('r1') + TRACE),
     place(1, 20, 'a', 0, 0) + place(2, 20, 'b', 0, 60) + place(3000, 21, 'top', 100, 100) + doaction(push('r2') + TRACE),
     doaction(show('a') + show('b')), place(4, 22, 'p', 0, 120) + doaction(push('r4') + TRACE),
     doaction(show('p.in1') + show('p.in2') + show('a')),
     doaction(callm('a', 'swapDepths', 10) + callm('p.in1', 'gotoAndStop', 3) + show('a') + STOP), doaction(show('a') + show('p.in1'))]
d = os.path.join(sys.argv[1], 'avm1_list_growth_queued_constructor'); os.makedirs(d, exist_ok=True)
open(d+'/test.swf','wb').write(swf(8, defs, f, w=200, h=200)); open(d+'/test.toml','w').write('num_frames = 8\n'); open(d+'/output.txt','a').close()
