#!/usr/bin/env python3
"""avm1_loaded_movie_input: one child.swf loaded into a clip of the timeline (t)
and into a createEmptyMovieClip clip (h). The child holds a button whose release
jumps to its frame 2 (another button there jumps back), a clip with
onClipEvent(press/release/rollOver/rollOut), a button inside a clip that jumps
the child's root, and a text field that takes the focus by a click.
avm1_loaded_movie_keys: the same child with a Key listener, an
onClipEvent(keyDown) clip and an on(keyPress "a") button.
Usage: make_input_probes.py <outdir>"""
import struct, sys, os, json
import make_mouse_probes as M
from make_mouse_probes import *
M.OUT = sys.argv[1]
GOTO = lambda n: op(0x81, struct.pack('<H', n))
def btn(bid, shape, conds):
    recs = bytes([0x0f]) + struct.pack('<HH', shape, 1) + b'\0\0\0'
    acts = b''
    for i, (fl, body) in enumerate(conds):
        body = struct.pack('<H', fl) + body + b'\0'
        acts += struct.pack('<H', 0 if i == len(conds) - 1 else 2 + len(body)) + body
    return tag(34, struct.pack('<HB', bid, 0) + struct.pack('<H', 2 + len(recs)) + recs + acts)
def place_ev(depth, cid, name, x, y, evs):
    b = bytes([0x80 | 0x26]) + struct.pack('<HH', depth, cid) + matrix_translate(x, y) + s(name)
    al = 0
    for f, _ in evs: al |= f
    b += struct.pack('<HI', 0, al)
    for f, a in evs: b += struct.pack('<II', f, len(a) + 1) + a + b'\0'
    return tag(26, b + struct.pack('<I', 0))
def edit(cid, w, h):   # input, bordered, no font
    fl = struct.pack('<BB', 0x20 | 0x80, 0x08)  # HasText? no: 0x80 HasText, 0x20 Multiline
    return tag(37, struct.pack('<H', cid) + rect(0, w*20, 0, h*20) + bytes([0x80, 0x08]) + s('') + s('txt'))
def call1(o, m, a): return a + push(1) + get(o) + push(m) + CALLM + POP
def ce(label): return trace_this(' ' + label)
def child(keys=False):
    defs = (square(1, 40, (255,0,0)) + square(2, 40, (0,160,0)) + square(3, 40, (0,0,255)) + square(4, 40, (200,0,200))
        + btn(10, 1, [(0x08, trace_this(' G release') + GOTO(1))])
        + btn(11, 2, [(0x08, trace_this(' back release') + GOTO(0))])
        + btn(12, 4, [(0x08, trace_this(' in release') + callm('_parent', 'gotoAndStop', 2))])
        + sprite(20, [plain(1, 3)]) + sprite(21, [plain(1, 12)]) + edit(30, 40, 20))
    if keys: defs += btn(13, 1, [(ord('a') << 9, trace_this(' keyPress a'))])
    evs = ([(0x400, ce('ev press')), (0x800, ce('ev release')), (0x2000, ce('ev rollOver')), (0x4000, ce('ev rollOut'))]
           if not keys else [(0x40, ce('ev keyDown')), (0x80, ce('ev keyUp'))])
    lis = (push('L_') + push(0, 'Object') + NEWOBJ + SETVAR + get('L_') + push('onSetFocus')
        + deffunc2('', ['o', 'n'], trace_concat(' focus ', push(Reg(1)), ' -> ', push(Reg(2))), flags=0, first_param_reg=1) + SETMEM
        + call1('Selection', 'addListener', get('L_')))
    if keys:
        lis = (push('L_') + push(0, 'Object') + NEWOBJ + SETVAR + get('L_') + push('onKeyDown')
            + deffunc1('', [], trace_concat('listener ', callm('Key', 'getCode', keep=True))) + SETMEM + call1('Key', 'addListener', get('L_')))
    f1 = (plain(1, 10, 10, 10) + place_ev(2, 20, 'c', 60, 10, evs) + place(3, 21, 'm', 110, 10) + place(4, 30, 'e', 10, 60)
        + (plain(6, 13, 60, 60) if keys else b'') + doaction(lis + trace_this(' f1') + STOP))
    f2 = (tag(28, struct.pack('<H', 1)) + plain(5, 11, 10, 10) + doaction(trace_this(' f2') + STOP))
    return swf(8, defs, [f1, f2], w=160, h=100)
def parent():
    late = doaction(push('ready') + TRACE + STOP)
    f = [place(1, 1, 't') + doaction(callm('_root', 'createEmptyMovieClip', 'h', 5) + setp('h', '_x', 200) + setp('h', '_y', 100)
        + callm('t', 'loadMovie', 'child.swf') + callm('h', 'loadMovie', 'child.swf')), b'', b'', b'', late]
    return swf(8, sprite(1, [b'']), f)
one = [(30, 30), (30, 30), (80, 30), (20, 70), (130, 30), (30, 30), (30, 30)]
clicks = one + [(x + 200, y + 100) for x, y in one]
write('avm1_loaded_movie_input', {'test.swf': parent(), 'child.swf': child()}, clicks, 6 + 4*len(clicks) + 3)
write('avm1_loaded_movie_keys', {'test.swf': parent(), 'child.swf': child(True)}, [], 20)
ev = [{'type': 'Wait'}]*6
for k in ({'Char': 'a'}, {'Char': 'b'}):
    ev += [{'type': 'KeyDown', 'key': k}, {'type': 'Wait'}, {'type': 'KeyUp', 'key': k}, {'type': 'Wait'}]
json.dump(ev, open(os.path.join(M.OUT, 'avm1_loaded_movie_keys', 'input.json'), 'w'), indent=1)
