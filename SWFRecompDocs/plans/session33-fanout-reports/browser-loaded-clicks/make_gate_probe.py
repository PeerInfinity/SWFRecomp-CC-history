"""avm1_clip_state_reads: things a script reads back from a clip after the timeline
or a script changed it, and a root goto that passes frames with playing sprites."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from avm1asm import *
from make_mouse_probes import square, trace_this

def matrix(sx, sy, x, y, r0=0.0, r1=0.0):
    def fb(v): return int(round(v * 65536))
    out = '1' + '{:05b}'.format(20) + ''.join(format(fb(v) & 0xFFFFF, '020b') for v in (sx, sy))
    if r0 or r1:
        out += '1' + '{:05b}'.format(20) + ''.join(format(fb(v) & 0xFFFFF, '020b') for v in (r0, r1))
    else: out += '0'
    out += '{:05b}'.format(16) + ''.join(format(int(v * 20) & 0xFFFF, '016b') for v in (x, y))
    out += '0' * ((8 - len(out) % 8) % 8)
    return int(out, 2).to_bytes(len(out) // 8, 'big')
def modify(depth, *m): return tag(26, bytes([0x05]) + struct.pack('<H', depth) + matrix(*m))

def call1(t, meth, arg): return push(0) + POP + arg + push(1) + get(t) + push(meth) + CALLM + POP
def getd(t): return callm(t, 'getDepth', keep=True)
def scale(t): return trace_concat(t + ' ', get(t+'._xscale'), ' ', get(t+'._yscale'), ' ', get(t+'._rotation'), ' ', get(t+'._x'))
def ct(c, t): return (push('ct') + get(t) + push(1, 'Color') + NEWOBJ + SETVAR + push('tr') + callm('ct', 'getTransform', keep=True) + SETVAR
    + trace_concat(c + ' ', get('tr.ra'), ' ', get('tr.aa'), ' ', get('tr.ab')))
def tell(t, code): return settarget(t) + code + settarget('')
def var(n): return push(n) + GETVAR

defs = square(1, 20, (200, 0, 0)) + sprite(2, [place(1, 1, 'q')]) + sprite(3, [doaction(trace_this(' s%d' % i) + (STOP if i == 8 else b'')) for i in range(1, 9)])
defs += sprite(5, [doaction(push('_rotation', 90) + SETVAR + push('_y', 7) + SETVAR + push('_visible', 0) + SETVAR)])
defs += sprite(4, [place(1, 3, 'in') + doaction(trace_this(' o1')), *[doaction(trace_this(' o%d' % i) + (STOP if i == 8 else b'')) for i in range(2, 9)]])
f1 = (place(1, 2, 'a') + place(5, 2, 'b', 40, 0) + place(6, 2, 'm', 40, 0) + place(8, 5, 'fs') + place(9, 1, 'sh') + doaction(
    callm('_root', 'createEmptyMovieClip', 'em', 30) + get('em') + push('v', 'emv') + SETMEM
    + get('a') + push('v', 'av') + SETMEM + get('b') + push('v', 'bv') + SETMEM
    + callm('a', 'duplicateMovieClip', 'dup', 20) + get('dup') + push('v', 'dupv') + SETMEM
    + push('v', 'rootv') + SETVAR
    + tell('em', trace_concat('in em ', var('v'), ' ', var('_name'))) + tell('dup', trace_concat('in dup ', var('v'), ' ', var('_name')))
    + tell('a', trace_concat('in a ', var('v'), ' ', var('../b:v'), ' ', var('/:v'), ' ', var('_parent.b.v'), ' ', var('../em:v')) + push('_alpha', 40) + SETVAR)
    + ct('a', 'a') + tell('dup', push('_alpha', 60) + SETVAR) + ct('dup', 'dup')
    + get('b') + push('_alpha', 70) + SETMEM + ct('b', 'b')
    + trace_concat('q ', getd('a.q'))
    + trace_concat('depths ', getd('a'), ' ', getd('b'), ' ', getd('dup'), ' ', getd('em'))))
f2 = modify(6, 2.0, 0.5, 60, 0) + doaction(trace_concat('fs ', get('fs._rotation'), ' ', get('fs._y'), ' ', get('fs._visible')) + tell('a', push('_x', 12) + SETVAR + push('_xscale', 50) + SETVAR + push('_name', 'a2') + SETVAR) + trace_concat('a2 ', get('a2._x'), ' ', get('a2._xscale'), ' ', get('a2._name')) + get('a2') + push('_name', 'a') + SETMEM + scale('m') + tell('m', trace_concat('tell m ', var('_xscale'), ' ', getd('this'))))
f3 = modify(6, 1.0, 1.0, 80, 0, 1.0, -1.0) + doaction(scale('m'))
f4 = doaction(call1('a', 'swapDepths', get('b')) + trace_concat('swapped ', getd('a'), ' ', getd('b')))
f5 = modify(6, 1.5, 1.5, 90, 0) + doaction(scale('a') + scale('m'))
f6 = place(40, 4, 'o') + doaction(push('f6') + TRACE)
fn = lambda i: doaction(push('f%d' % i) + TRACE)
f7 = doaction(push('f7') + TRACE + callm('_root', 'gotoAndStop', 10))
f10 = doaction(push('f10') + TRACE + STOP)
d = sys.argv[1]
open(d + '/test.swf', 'wb').write(swf(8, defs, [f1, f2, f3, f4, f5, f6, f7, fn(8), fn(9), f10]))
open(d + '/test.toml', 'w').write('num_frames = 18\n')
