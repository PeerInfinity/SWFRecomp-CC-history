"""Builds the two Flash probes of w1-avm1-target-paths (see the report, LOCAL ORACLE REQUESTS).
Run from the repo root: python3 <this file>"""
import sys, pathlib, struct
HERE = pathlib.Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'ruffle-tests').is_dir())
sys.path.insert(0, str(ROOT / 'ruffle-tests/tests/swfs/regression/_lib'))
from avm1asm import *
from avm1asm import _rec
GET_PROPERTY, SET_PROPERTY, SET_TARGET2 = _rec(0x22), _rec(0x23), _rec(0x20)
STRING_ADD = _rec(0x21)

def frame(body):
    kid = define_sprite(1, [b''])
    clip = define_sprite(2, [place_object2(1, 1, 'child', 20, 0)])
    return kid + clip, place_object2(1, 2, 'a', 40, 0) + do_action(body)

# --- SWF6: what a path does when it runs into a string, a level or `this`.
b = set_var('root_var', 5) + set_var('a:s', 'str') + set_var('a:o', 7)
PATHS = ['a.s', 'a.s.t', 'a:s:t', 'a/s', 'a.s.', 'a..child', 'a...', 'a..', '_level0..a', '_level0...a', '_level0.',
         'this.a', 'this/a', 'this:a', '/this/a', 'a.this', '_root.this', 'a._level0', 'a._root', 'a/_flash0/a',
         '_level0:/', 'a:/', 'a:/child', '/_level0/a/child', '/_flash0:root_var', '_level1', '/_level1', 'a.length']
for p in PATHS:
    b += trace_str('path ' + p)
    b += trace_expr('  x:', push(p, 0) + GET_PROPERTY)
    b += trace_expr('  eval:', push(p) + GET_VARIABLE + TYPEOF)
    b += push(p) + SET_TARGET2 + trace_expr('  tell:', push('', 13) + GET_PROPERTY) + push('') + SET_TARGET2
    b += trace_str('  set') + push(p, 0, 3) + SET_PROPERTY + push('a', 0, 2) + SET_PROPERTY + push('/', 0, 0) + SET_PROPERTY
pre, fr = frame(b)
swf_file(HERE / 'path_probe_swf6/test.swf', [fr], version=6, prefix=pre)

# --- SWF4: _rotation and the scales read from the matrix; which strings are numbers.
def tr(label, prop):
    return push(label, '/a', prop) + GET_PROPERTY + STRING_ADD + TRACE
b = b''
def st(prop, v):
    return push('/a', prop, v) + SET_PROPERTY
for rot in (30, 45, 90, 135, -30, 180, 270, 400):
    b += st(2, 100) + st(3, 100) + st(10, rot)
    b += tr('rot %d r=' % rot, 10) + tr('  xs=', 2) + tr('  ys=', 3)
for xs, ys in ((50, 100), (-50, 100), (100, -50), (0, 100), (100, 0)):
    b += st(2, 100) + st(3, 100) + st(10, 30) + st(2, xs) + st(3, ys)
    b += tr('scale %d,%d r=' % (xs, ys), 10) + tr('  xs=', 2) + tr('  ys=', 3)
    b += st(2, 100) + tr('  again xs=', 2) + tr('  r=', 10)
b += st(3, 100) + st(10, 0)
for s in (' 10', '10 ', '+10', '1e1', '.5', '5.', '0x10', '010', '-', '1e', '10,5'):
    b += st(0, 1) + st(0, s) + tr('"%s" x=' % s, 0)
pre, fr = frame(b)
swf_file(HERE / 'scale_probe_swf4/test.swf', [fr], version=4, prefix=pre)
for d in ('path_probe_swf6', 'scale_probe_swf4'):
    (HERE / d / 'test.toml').write_text('num_ticks = 1\n')
