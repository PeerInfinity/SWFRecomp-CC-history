#!/usr/bin/env python3
"""Does an AVM1 field paint a line that only partly fits its height, when the lines
end in hard breaks? Eight device fields, 4 lines each, bordered, heights 38 to 50 px,
the second row scrolled to line 2. Stage 200 x 200, SWF 8, quality LOW.

Usage: python3 create_test_swf.py   (from the repo root) -> test.swf beside this file.
"""
import pathlib
import sys

sys.path.insert(0, 'ruffle-tests/tests/swfs/regression/_lib')
from avm1asm import *  # noqa

out = set_member(get_var('_root'), '_quality', 'LOW')
for row in (0, 1):
    for i in range(4):
        n = 'f%d_%d' % (row, i)
        out += call_method(get_var('this'), 'createTextField', n, 10 + 10 * row + i, 5 + 48 * i, 10 + 90 * row, 42, 38 + 4 * i)
        out += set_member(get_var(n), 'border', True) + set_member(get_var(n), 'multiline', True)
        out += set_member(get_var(n), 'text', 'Ag1\rAg2\rAg3\rAg4')
        if row:
            out += set_member(get_var(n), 'scroll', 2)
        out += trace_expr(n + ' bottomScroll ', get_path(n, 'bottomScroll'), ' maxscroll ', get_path(n, 'maxscroll'))
swf_file(pathlib.Path(__file__).with_name('test.swf'), [do_action(out + STOP)], version=8)
