#!/usr/bin/env python3
"""Three AVM1 mouse probes, each a directory with test.swf, test.toml and input.json.

loaded_button     one child.swf loaded into a clip of the timeline (t) and into
                  a createEmptyMovieClip clip (h). The child holds a button at
                  (10,10), a button inside a sprite, and a clip with handlers.
inherited         handlers on the prototype of a registered class, then a
                  handler on MovieClip.prototype; a button inside each clip.
hitarea_claim     a clip with handlers, a hitArea elsewhere and a button inside
                  its own art; a button below the hit area.

Usage: make_mouse_probes.py [outdir]   (default: beside this file)
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from avm1asm import *  # noqa

OUT = sys.argv[1] if len(sys.argv) > 1 else HERE


def sbits(v, n):
    return format(v & ((1 << n) - 1), '0%db' % n)


def square(sid, px, rgb):
    w = px * 20
    nb = w.bit_length() + 1
    body = struct.pack('<H', sid) + rect(0, w, 0, w) + b'\x01\x00' + bytes(rgb) + b'\x00'
    b = '0001' + '0000' + '0' + '0' + '0' + '0' + '1' + '1' + '00001' + '0' + '0' + '1'
    for dx, dy in ((w, 0), (0, w), (-w, 0), (0, -w)):
        b += '1' + '1' + format(nb - 2, '04b') + '1' + sbits(dx, nb) + sbits(dy, nb)
    b += '000000'
    b += '0' * ((8 - len(b) % 8) % 8)
    return tag(2, body + int(b, 2).to_bytes(len(b) // 8, 'big'))


def trace_this(label):
    return push('this') + GETVAR + push(label) + ADD2 + TRACE


CONDS = [(0x01, 'rollOver'), (0x02, 'rollOut'), (0x04, 'press'), (0x08, 'release')]


def button2(bid, shape_id, name):
    recs = bytes([0x0f]) + struct.pack('<HH', shape_id, 1) + b'\x00' + b'\x00' + b'\x00'
    acts = b''
    for i, (flag, ev) in enumerate(CONDS):
        body = bytes([flag, 0]) + trace_this(' %s %s' % (name, ev)) + b'\x00'
        size = 0 if i == len(CONDS) - 1 else 2 + len(body)
        acts += struct.pack('<H', size) + body
    return tag(34, struct.pack('<HB', bid, 0) + struct.pack('<H', 2 + len(recs)) + recs + acts)


def plain(depth, cid, x=0, y=0):
    """PlaceObject2 without a name."""
    if x or y:
        return tag(26, bytes([0x06]) + struct.pack('<HH', depth, cid) + matrix_translate(x, y))
    return tag(26, bytes([0x02]) + struct.pack('<HH', depth, cid))


def handler(path, ev):
    return get(path) + push(ev) + deffunc1('', [], trace_this(' ' + ev)) + SETMEM


def handlers(path, evs=('onRollOver', 'onRollOut', 'onPress', 'onRelease')):
    return b''.join(handler(path, e) for e in evs)


def setp(path, prop, val):
    return get(path) + push(prop) + (val if isinstance(val, bytes) else push(val)) + SETMEM


def write(name, files, steps, frames, empty=(395, 295), wait=6):
    """steps: positions to click, or ('mark',) for a pause; each click is move,
    press, release, then a move to `empty`."""
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    for fn, data in files.items():
        open(os.path.join(d, fn), 'wb').write(data)
    ev = [{'type': 'Wait'}] * wait
    for x, y in steps:
        for e in ({'type': 'MouseMove', 'pos': [x, y]},
                  {'type': 'MouseDown', 'pos': [x, y], 'btn': 'Left'},
                  {'type': 'MouseUp', 'pos': [x, y], 'btn': 'Left'},
                  {'type': 'MouseMove', 'pos': list(empty)}):
            ev += [e, {'type': 'Wait'}]
    open(os.path.join(d, 'input.json'), 'w').write(
        '[\n' + ',\n'.join(' ' + json.dumps(e) for e in ev) + '\n]\n')
    open(os.path.join(d, 'test.toml'), 'w').write('num_frames = %d\n' % frames)


# ---------------------------------------------------------------- loaded_button
def child():
    defs = (square(1, 40, (255, 0, 0)) + square(2, 40, (0, 160, 0)) + square(3, 40, (0, 0, 255))
            + button2(10, 1, 'B') + button2(11, 2, 'S')
            + sprite(20, [plain(1, 11)]) + sprite(21, [plain(1, 3)]))
    f = (plain(1, 10, 10, 10) + place(2, 20, 's', 60, 10) + place(3, 21, 'c', 110, 10)
         + doaction(handlers('c') + trace_this(' loaded') + STOP))
    return swf(8, defs, [f], w=160, h=60)


def loaded_button():
    defs = sprite(1, [b''])
    late = doaction(push('ready') + TRACE + STOP)
    clicks = [(30, 30), (80, 30), (130, 30), (230, 130), (280, 130), (330, 130), (190, 130)]
    f = [place(1, 1, 't', 0, 0)
         + doaction(callm('_root', 'createEmptyMovieClip', 'h', 5)
                    + setp('h', '_x', 200) + setp('h', '_y', 100)
                    + callm('t', 'loadMovie', 'child.swf')
                    + callm('h', 'loadMovie', 'child.swf')), b'', b'', b'', late]
    write('loaded_button', {'test.swf': swf(8, defs, f), 'child.swf': child()}, clicks,
          6 + 4 * len(clicks) + 3)


# -------------------------------------------------------------------- inherited
def inherited():
    # Every clip: a 100 px square with a 40 px button at (30,30) inside.
    defs = (square(1, 100, (255, 200, 0)) + square(2, 40, (0, 0, 255)) + button2(10, 2, 'B')
            + sprite(20, [plain(1, 1) + plain(2, 10, 30, 30)]) + export(20, 'Reg')
            + sprite(21, [plain(1, 1) + plain(2, 10, 30, 30)]))
    cls = (push('Reg_') + deffunc1('', [], b'') + SETVAR
           + get('Reg_') + push('prototype') + push(0, 'MovieClip') + NEWOBJ + SETMEM
           + handlers('Reg_.prototype')
           + get('Reg_') + push('Reg') + push(2) + get('Object') + push('registerClass') + CALLM + POP)
    f1 = doaction(cls)
    f2 = (place(1, 20, 'r', 0, 0) + place(2, 21, 'n', 150, 0)
          + doaction(push('ready') + TRACE))
    #   clicks 1..4 happen before the root adds a handler to MovieClip.prototype
    clicks = [(10, 10), (50, 50), (160, 10), (200, 50)] * 2
    waits = [b''] * (6 + 16 - 2 - 1)
    f3 = doaction(push('MovieClip.prototype.onRelease') + TRACE
                  + get('MovieClip.prototype') + push('onRelease')
                  + deffunc1('', [], trace_this(' proto onRelease')) + SETMEM + STOP)
    write('inherited', {'test.swf': swf(8, defs, [f1, f2] + waits + [f3])}, clicks, 6 + 4 * 8 + 3)


# ---------------------------------------------------------------- hitarea_claim
def hitarea_claim():
    # p: 100 px square at (0,0) with a button inside; its hit area `a` is a
    # 100 px clip at (200,0) with button B2 below it. q: the same without
    # a hitArea, at (0,150).
    defs = (square(1, 100, (255, 200, 0)) + square(2, 40, (0, 0, 255)) + square(3, 100, (0, 200, 0))
            + button2(10, 2, 'B') + button2(11, 2, 'B2')
            + sprite(20, [plain(1, 1) + plain(2, 10, 30, 30)]) + sprite(21, [plain(1, 3)]))
    f = (plain(1, 11, 230, 30) + place(2, 21, 'a', 200, 0) + place(3, 20, 'p', 0, 0)
         + place(4, 20, 'q', 0, 150)
         + doaction(handlers('p') + handlers('q') + setp('p', 'hitArea', get('a'))
                    + push('ready') + TRACE + STOP))
    clicks = [(10, 10), (50, 50), (210, 10), (250, 50), (10, 160), (50, 200)]
    write('hitarea_claim', {'test.swf': swf(8, defs, [f])}, clicks, 6 + 4 * len(clicks) + 3)


loaded_button()
inherited()
hitarea_claim()
