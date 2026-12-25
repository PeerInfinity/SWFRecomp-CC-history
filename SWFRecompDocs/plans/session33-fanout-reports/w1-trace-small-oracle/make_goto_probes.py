#!/usr/bin/env python3
"""Root navigation of a main movie (5 frames), from three places and in two forms.

  ef_method   _root.onEnterFrame calls _root.<method>()
  ef_opcode   the same steps as GotoFrame / Play / Stop / NextFrame / PrevFrame
  clip_method the handler sits on a sprite: s.onEnterFrame calls _root.<method>()
  fs_method   the root's own frame scripts call _root.<method>() (step = nth script)
  fs_opcode   the same with the opcodes

Usage: make_goto_probes.py LIBDIR OUTDIR   (LIBDIR = ruffle-tests/tests/swfs/regression/_lib)
"""
import pathlib, sys
sys.path.insert(0, sys.argv[1])
from avm1asm import *  # noqa
OUT = pathlib.Path(sys.argv[2])
STEPS = [(3, 'gotoAndStop', 2), (6, 'play'), (8, 'prevFrame'), (11, 'play'), (12, 'nextFrame'),
         (15, 'gotoAndPlay', 2), (17, 'stop'), (19, 'gotoAndPlay', 4), (23, 'gotoAndStop', 5),
         (25, 'nextFrame'), (26, 'play'), (28, 'gotoAndStop', 99), (31, 'gotoAndStop', 99),
         (32, 'gotoAndStop', 2), (34, 'play'), (35, 'gotoAndPlay', 99), (38, 'gotoAndStop', 1),
         (40, 'prevFrame'), (41, 'play'), (44, 'gotoAndStop', 4), (46, 'play'), (47, 'nextFrame'),
         (48, 'prevFrame')]
# A stopped root runs no frame script, so these steps go on playing where the others stop.
FS = [(2, 'gotoAndPlay', 4), (5, 'gotoAndPlay', 2), (8, 'gotoAndPlay', 99), (9, 'nextFrame'), (12, 'prevFrame')]
FS2 = [(2, 'gotoAndStop', 4), (4, 'prevFrame'), (6, 'nextFrame'), (9, 'gotoAndStop', 99)]


def opcode(m, *a):
    return {'gotoAndStop': lambda: goto_frame(a[0] - 1) + STOP, 'gotoAndPlay': lambda: goto_frame(a[0] - 1) + PLAY,
            'play': lambda: PLAY, 'stop': lambda: STOP, 'nextFrame': lambda: NEXT_FRAME,
            'prevFrame': lambda: PREV_FRAME}[m]()


def method(m, *a):
    return call_method(get_var('_root'), m, *a)


def root_frame():
    return get_path('_root', '_currentframe')


def steps(table, form):
    code = b''
    for n, m, *a in table:
        body = trace_str('-> %s %s' % (m, ' '.join(map(str, a)))) + form(m, *a) + trace_expr('now ', root_frame())
        code += get_var('n') + push(n) + EQUALS2 + b'\x12' + if_(len(body)) + body
    return code


def function(body):
    return b'\x9b' + struct.pack('<H', 5) + b'\0' + struct.pack('<HH', 0, len(body)) + body


def count(word):
    return set_var('n', get_var('n') + push(1) + ADD2) + trace_expr(word + ' ', get_var('n'), ' in ', root_frame())


def write(name, frames, ticks, prefix=b''):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    swf_file(d / 'test.swf', frames, version=8, frame_rate=24, prefix=prefix)
    (d / 'test.toml').write_text('num_ticks = %d\n' % ticks)


def handler_movie(name, form, owner):
    fn = function(count_root() + steps_root(form))
    once = set_var('n', 0) + set_member(owner, 'onEnterFrame', fn)
    init = get_var('n') + TYPEOF + push('undefined') + EQUALS2 + b'\x12' + if_(len(once)) + once
    place = place_object2(1, 1, 's', 0, 0)
    write(name, [(place if i == 1 else b'') + do_action(trace_str('frame %d' % i) + (init if i == 1 else b''))
                 for i in range(1, 6)], 54, define_sprite(1, [b'']))


def count_root():
    return count('tick')


def steps_root(form):
    return steps(STEPS, form)


def script_movie(name, form, table):
    init = set_var('n', 0)
    init = get_var('n') + TYPEOF + push('undefined') + EQUALS2 + b'\x12' + if_(len(init)) + init
    write(name, [do_action((init if i == 1 else b'') + trace_str('frame %d' % i) + count('script') + steps(table, form))
                 for i in range(1, 6)], 24)


handler_movie('ef_method', method, get_var('_root'))
handler_movie('ef_opcode', opcode, get_var('_root'))
handler_movie('clip_method', method, get_var('s'))
for f, w in ((method, 'method'), (opcode, 'opcode')):
    script_movie('fs_play_' + w, f, FS)
    for i, s in enumerate(FS2):
        script_movie('fs_stop%d_%s' % (i + 1, w), f, [s])
