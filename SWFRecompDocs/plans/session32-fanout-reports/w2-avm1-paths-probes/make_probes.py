"""Builds the Flash probes of w2-avm1-paths (see the report, LOCAL ORACLE REQUESTS).
Run from the repo root: python3 <this file> [output directory]"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'ruffle-tests').is_dir())
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
sys.path.insert(0, str(ROOT / 'ruffle-tests/tests/swfs/regression/_lib'))
from avm1asm import *  # noqa: E402,F403
from avm1asm import _rec  # noqa: E402

GET_PROPERTY, SET_PROPERTY, STRING_ADD = _rec(0x22), _rec(0x23), _rec(0x21)


def movie(name, body, version):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    prefix = define_sprite(1, [b'']) + define_sprite(2, [place_object2(1, 1, 'child', 20, 0)])
    swf_file(d / 'test.swf', [place_object2(1, 2, 'a', 40, 0) + do_action(body)],
             version=version, prefix=prefix)
    (d / 'test.toml').write_text('num_ticks = 1\n')


# 1. Which clip setProperty reaches: the child, the clip, the root or none.
PATHS = ['a/child', 'a:child', 'a.child', '/a/child', '/a:child', 'a/child/', '_level0/a/child',
         '_level0:a:child', '_root.a.child', '/a', 'a/', 'a:', '../a', 'a/../a', 'A/CHILD', '']


def set_property(version):
    b = b''
    for p in PATHS:
        b += push(p, 0, 33) + SET_PROPERTY
        b += push('"' + p + '" child=', '/a/child', 0) + GET_PROPERTY + STRING_ADD + TRACE
        b += push('  a=', '/a', 0) + GET_PROPERTY + STRING_ADD + TRACE
        b += push('  root=', '/', 0) + GET_PROPERTY + STRING_ADD + TRACE
        b += push('/a/child', 0, 1) + SET_PROPERTY + push('/a', 0, 2) + SET_PROPERTY
        b += push('/', 0, 0) + SET_PROPERTY
    return b


for v in (4, 6):
    movie('set_property_reach_swf%d' % v, set_property(v), v)

# 2. `eval` of a name that ends in a primitive: when the debug line appears.
EVALS = ['s.length', 'a.s.length', 'a.n.x', 'a.b.x', 'a.u.x', 'a:n', 'a:n:x', 'a/n', 'a/n/x',
         '/a/s', '/a/s/t', '/a:s:t', 's.t', 's/t', 's:t', 'missing.x', 'missing/x', 'a.missing.x']
b = set_var('s', 'str') + set_var('a:s', 'str') + set_var('a:n', 0) + set_var('a:o', 7)
b += push('a:b') + push(True) + SET_VARIABLE + push('a:u') + push(None) + SET_VARIABLE
for p in EVALS:
    b += trace_str('eval ' + p) + trace_expr('  ', push(p) + GET_VARIABLE + TYPEOF)
movie('eval_primitive_swf6', b, 6)
movie('eval_primitive_swf8', b, 8)

# 3. SWF 4 `_rotation`, to find Flash's arctangent: every degree and some twentieths.
b = b''
for k in list(range(0, 91)) + [x / 20 for x in range(1, 40)]:
    b += push('/a', 10, k) + SET_PROPERTY
    b += push('%s r=' % k, '/a', 10) + GET_PROPERTY + STRING_ADD + TRACE
movie('swf4_rotation_scan', b, 4)
