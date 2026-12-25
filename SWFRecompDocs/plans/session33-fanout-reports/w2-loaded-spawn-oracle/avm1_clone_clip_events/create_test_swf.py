#!/usr/bin/env python3
"""avm1_clone_clip_events: a copy takes the clip events of its source.

The same clip stands in a clip of a movie that was never loaded (p), in a movie loaded into
a clip of the timeline (t) and in one loaded into a createEmptyMovieClip clip (h).  `src` has
clip events (press, release, rollOver, rollOut, mouseDown, unload); `c1` is a CloneSprite copy
of it.  The mouse (input.json) goes over c1 and clicks it, in p, t and h, then clicks src.
Then every c1 is made anew under the same name at the same depth (its variable is gone), and
the main timeline removes the three by path: `p.c1`, `/t/c1`, `_level0.h.c1`.

Usage: create_test_swf.py [outdir]   (default: beside this file)
"""
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for up in HERE.parents:   # beside regression/_lib, or in the repo's docs
    for lib in (up / '_lib', up / 'ruffle-tests/tests/swfs/regression/_lib'):
        if lib.is_dir():
            sys.path.insert(0, str(lib))
from avm1asm import *  # noqa

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
CLONE, REMOVE = b'\x24', b'\x25'
EVENTS = ((0x400, 'press'), (0x800, 'release'), (0x2000, 'rollOver'), (0x4000, 'rollOut'), (0x10, 'mouseDown'), (EV_UNLOAD, 'unload'))


def this(label):
    return get_var('this') + push(label) + b'\x47' + TRACE


def get(path):
    return get_path(*path.split('.'))


def clone(v):
    return push('src', 'c1', 16384 + 11) + CLONE + get('c1') + push('_x', 50) + SET_MEMBER + trace_expr('v ', get('this.c1.v')) \
        + get('c1') + push('v', v) + SET_MEMBER


BODY = [place_object2(2, 2, 'src', 200, 200, clip_actions=[(f, this(' ' + n)) for f, n in EVENTS]) + do_action(this(' make') + clone('one'))]
BODY += [b''] * 44 + [do_action(this(' again') + clone('two') + STOP)]
DEFS = (define_shape_rect(1, 10, 10, (200, 0, 0)) + define_sprite(2, [place_object2(1, 1, 'q', 0, 0)])
        + define_sprite(6, BODY) + define_sprite(7, [b'']))
ROOT = [place_object2(1, 6, 'p', 0, 0) + place_object2(2, 7, 't', 0, 800)
        + do_action(call_method(get_var('_root'), 'createEmptyMovieClip', 'h', 5) + get('h') + push('_y', 80) + SET_MEMBER
                    + call_method(get('t'), 'loadMovie', 'child.swf') + call_method(get('h'), 'loadMovie', 'child.swf'))]
ROOT += [b''] * 54 + [do_action(b''.join(push('remove ' + p) + TRACE + push(p) + REMOVE for p in ('p.c1', '/t/c1', '_level0.h.c1')))]
ROOT += [b'', do_action(b''.join(trace_expr(n + ' ', get('_root.%s.c1' % n), ' ', get('_root.%s.src' % n)) for n in 'pth') + STOP)]

swf_file(OUT / 'test.swf', ROOT, w=100, h=120, prefix=DEFS)
swf_file(OUT / 'child.swf', BODY, w=100, h=40, prefix=DEFS)

steps = [{'type': 'Wait'}] * 6
for y in (15, 55, 95):
    for x in (55, 15):
        steps += [{'type': 'MouseMove', 'pos': [x, y]}, {'type': 'Wait'}, {'type': 'MouseDown', 'pos': [x, y], 'btn': 'Left'}, {'type': 'Wait'},
                  {'type': 'MouseUp', 'pos': [x, y], 'btn': 'Left'}, {'type': 'Wait'}, {'type': 'MouseMove', 'pos': [90, 5]}, {'type': 'Wait'}]
(OUT / 'input.json').write_text('[\n' + ',\n'.join(' ' + json.dumps(s) for s in steps) + '\n]\n')
