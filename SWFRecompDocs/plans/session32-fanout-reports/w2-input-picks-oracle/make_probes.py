#!/usr/bin/env python3
"""Builds the oracle probes of the slot w2-input-picks (session 32). One directory per movie, each with test.swf and test.toml.
Nothing here has been run in Flash. Usage: make_probes.py [<repo root>]   (default: four directories up from this file)
"""
import pathlib, struct, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[3]
sys.path.insert(0, str(ROOT / 'ruffle-tests/tests/swfs/regression/_lib'))
from avm1asm import *  # noqa: E402,F403

THIS = get_var('this')
ADD, MUL, DIV, LESS, NOT = (bytes([c]) for c in (0x47, 0x0C, 0x0D, 0x48, 0x12))


def func(body, *params):
    """Leaves an anonymous function on the stack."""
    head = b'\0' + struct.pack('<H', len(params)) + b''.join(p.encode() + b'\0' for p in params) + struct.pack('<H', len(body))
    return b'\x9b' + struct.pack('<H', len(head)) + head + body


def call_fn(name, *args):
    code = b''.join(a if isinstance(a, bytes) else push(a) for a in reversed(args))
    return code + push(len(args), name) + CALL_FUNCTION


def movie(name, frames, version=8, ticks=None, **kw):
    d = HERE / name
    d.mkdir(exist_ok=True)
    swf_file(d / 'test.swf', frames, version=version, **kw)
    (d / 'test.toml').write_text('num_ticks = %d\n' % (ticks or len(frames)))


# --- w1-gnash-input request 1: the hidden clip ---------------------------------------------------------------------------
def hidden_clip():
    proto = get_path('MovieClip', 'prototype')
    f1 = b''
    for h in ('onEnterFrame', 'onKeyDown', 'onKeyUp', 'onLoad', 'onUnload'):
        f1 += set_member(proto, h, func(trace_expr(h + ' ', THIS, ' typeof ', THIS + TYPEOF, ' frame ', get_path('_root', '_currentframe'))))
    f1 += call_method(get_var('_root'), 'createEmptyMovieClip', 'made', 5) + trace_str('f1 end')
    frames = [place_object2(1, 1, 'placed') + do_action(f1)]
    frames += [do_action(trace_str('f%d' % i)) for i in (2, 3)]
    frames += [do_action(trace_str('press now')) + b'']
    frames += [b''] * 60
    # stop() at the end: the root and its clips go on with their enterFrame, so the last frame removes the handler
    frames += [do_action(set_member(proto, 'onEnterFrame', push(None)) + trace_str('// Done') + STOP)]
    movie('hidden_clip', frames, prefix=define_sprite(1, [b'']))


# --- request 2: what sends onScroller ------------------------------------------------------------------------------------
def on_scroller():
    t = get_var('t')
    state = ('scroll ', get_path('t', 'scroll'), ' bottom ', get_path('t', 'bottomScroll'), ' max ', get_path('t', 'maxscroll'),
             ' h ', get_path('t', 'hscroll'), ' maxh ', get_path('t', 'maxhscroll'))
    lines = lambda n: '\r'.join(['line'] * n)
    make = call_method(get_var('_root'), 'createTextField', 't', 1, 10, 10, 100, 60) + set_member(t, 'multiline', True)
    make += set_member(t, 'text', lines(20))
    make += set_member(t, 'onScroller', func(trace_expr('  onScroller arg ', get_path('arguments', 'length'), ' ', *state)))
    steps = [('make', make),
             ('scroll = 2', set_member(t, 'scroll', 2)),
             ('scroll = 2 again', set_member(t, 'scroll', 2)),
             ('scroll = 3; scroll = 2', set_member(t, 'scroll', 3) + set_member(t, 'scroll', 2)),
             ('scroll = 4; scroll = 5', set_member(t, 'scroll', 4) + set_member(t, 'scroll', 5)),
             ('scroll = 999', set_member(t, 'scroll', 999)),
             ('scroll = 1', set_member(t, 'scroll', 1)),
             ('text of 40 lines', set_member(t, 'text', lines(40))),
             ('text of 41 lines, maxscroll read', set_member(t, 'text', lines(41)) + trace_expr('  read ', get_path('t', 'maxscroll'))),
             ('scroll = 30', set_member(t, 'scroll', 30)),
             ('text of 10 lines', set_member(t, 'text', lines(10))),
             ('text of 2 lines', set_member(t, 'text', lines(2))),
             ('one wide line', set_member(t, 'text', 'wide ' * 40)),
             ('maxhscroll read', trace_expr('  read ', get_path('t', 'maxhscroll'))),
             ('hscroll = 5', set_member(t, 'hscroll', 5)),
             ('hscroll = 5 again', set_member(t, 'hscroll', 5)),
             ('hscroll = 0', set_member(t, 'hscroll', 0)),
             ('text of 20 lines', set_member(t, 'text', lines(20))),
             ('_height = 30', set_member(t, '_height', 30)),
             ('wordWrap = true', set_member(t, 'wordWrap', True)),
             ('20 lines, then replaceText at the start', set_member(t, 'text', lines(20)) + call_method(t, 'replaceText', 0, 4, lines(5)))]
    frames = []
    for name, code in steps:
        frames += [do_action(trace_str('* ' + name) + code + trace_expr('  end of script: ', *state)),
                   do_action(trace_expr('  next frame: ', *state)), b'']
    movie('on_scroller', frames + [do_action(trace_str('// Done') + STOP)])


# --- request 3: onUnload that calls a bare getDepth() -------------------------------------------------------------------
def on_unload():
    handler = lambda tag_: func(
        trace_expr(tag_ + ' this ', THIS, ' getDepth() ', call_fn('getDepth'), ' this.getDepth() ', call_method(THIS, 'getDepth', discard=False))
        + set_var('mark', tag_) + trace_expr('  mark ', get_var('mark'), ' this.mark ', get_path('this', 'mark'), ' _root.mark ', get_path('_root', 'mark')))
    for v in (5, 6, 7, 8):
        child = define_sprite(1, [do_action(set_member(THIS, 'onUnload', handler('in child')))])
        plain = define_sprite(2, [b''])
        # b: the same handler defined on the root. c: removed by removeMovieClip instead of by the timeline.
        f1 = (place_object2(3, 1, 'a') + place_object2(4, 2, 'b')
              + do_action(set_member(get_var('b'), 'onUnload', handler('on root')) + set_var('mark', 'unset')))
        after = lambda n: trace_expr(n + ': _root.mark ', get_path('_root', 'mark'), ' a ', get_path('_root', 'a'), ' b ', get_path('_root', 'b')) + set_var('mark', 'unset')
        dup = call_method(get_var('_root'), 'createEmptyMovieClip', 'c', 9) + set_member(get_var('c'), 'onUnload', handler('created'))
        frames = [f1, do_action(after('f2')), remove_object2(3) + do_action(after('f3 a gone')), do_action(after('f4')),
                  remove_object2(4) + do_action(after('f5 b gone')), do_action(after('f6') + dup),
                  do_action(call_method(get_var('c'), 'removeMovieClip') + after('f7 c removed')), do_action(after('f8')),
                  do_action(trace_str('// Done') + STOP)]
        movie('on_unload_sv%d' % v, frames, version=v, prefix=child + plain)


# --- w1-avm1-captured-rules request 1, and the caps and joins ------------------------------------------------------------
def scan(label, target, x, y, dx, dy):
    """61 points from -3 to 3 px along (dx, dy) in steps of 1/20, as in pre-launch-oracles/avm1_hittest_strokes."""
    at = lambda o, d: push(float(o), float(d)) + get_var('i') + MUL + push(20) + DIV + ADD
    hit = call_method(target, 'hitTest', at(x, dx), at(y, dy), True, discard=False)
    body = push('h') + get_var('h') + hit + if_(len(push('.')) + 5) + push('.') + jump(len(push('#'))) + push('#')
    body += ADD + SET_VARIABLE + push('i') + get_var('i') + push(1) + ADD + SET_VARIABLE
    test = get_var('i') + push(31) + LESS + NOT
    loop = test + if_(len(body) + 5) + body
    return (set_var('h', '') + set_var('i', -30) + loop + jump(-(len(loop) + 5))
            + trace_expr('%s (%g,%g) (%g,%g) ' % (label, x, y, dx, dy), get_var('h')))


def draw(paths, w, x, y, scale=100, caps='none', joint='miter', limit=3, fill=False):
    m = get_var('m')
    c = set_var('m', call_method(get_var('_root'), 'createEmptyMovieClip', 'm1', 11, discard=False))
    c += call_method(m, 'lineStyle', w, 0, 100, False, 'normal', caps, joint, limit)
    if fill: c += call_method(m, 'beginFill', 255)
    for i, p in enumerate(paths): c += call_method(m, 'lineTo' if i else 'moveTo', *p)
    c += set_member(m, '_x', push(float(x))) + set_member(m, '_y', push(float(y)))
    if scale != 100: c += set_member(m, '_xscale', scale) + set_member(m, '_yscale', scale)
    return c


GONE = call_method(get_var('m'), 'removeMovieClip')


def strokes_slopes():
    ends = {'1:2': (20, 10), '45': (20, 20), '135': (20, -20)}
    frames = []
    for slope, (ex, ey) in ends.items():
        half = lambda w: w / 2 * (ex * ex + ey * ey) ** 0.5 / ex     # vertical half extent of the stroke in the middle
        for w, scale in ((1, 100), (2, 100), (3, 100), (10, 100), (6, 30)):
            code = b''
            k100 = 1 if scale == 100 else 3               # the scaled clip is drawn three times as long
            path = [(-ex * k100, -ey * k100), (ex * k100, ey * k100)]
            for k in range(4):
                for j in range(4):
                    x, y, h = 200 + k / 4, 200 + j / 4, half(w * scale / 100)
                    code += draw(path, w, x, y, scale)
                    name = '%s w%g%s at %g,%g' % (slope, w, '' if scale == 100 else ' scale %d' % scale, x, y)
                    code += scan(name + ' top', get_var('m'), 200, round(200 - h), 0, 1)
                    code += scan(name + ' bottom', get_var('m'), 200, round(200 + h), 0, 1) + GONE
            frames.append(do_action(code))
    movie('strokes_slopes', frames + [do_action(trace_str('// Done') + STOP)], w=400, h=400)


def strokes_caps_joins():
    frames = []
    for w in (2, 10, 20):
        code = b''
        for caps in ('none', 'round', 'square'):
            for x, y in ((200, 200), (200.25, 200.35), (200.5, 200.6)):
                # A level line: past its right end, on the axis and at 0.35 of the width from it (a round cap is shorter there).
                n = 'cap %s w%d at %g,%g' % (caps, w, x, y)
                code += draw([(-20, 0), (20, 0)], w, x, y, caps=caps)
                code += scan(n + ' axis, butt end', get_var('m'), 220, 200, 1, 0) + scan(n + ' axis, cap end', get_var('m'), 220 + w / 2, 200, 1, 0)
                code += scan(n + ' off axis', get_var('m'), 220 + w / 2 - 1, 200 + 0.35 * w, 1, 0) + GONE
            code += draw([(0, 0), (0, 0)], w, 200, 200, caps=caps)
            code += scan('point %s w%d' % (caps, w), get_var('m'), 200 + w / 2, 200, 1, 0) + GONE
        frames.append(do_action(code))
        code = b''
        for joint, limit in (('miter', 3), ('miter', 1), ('miter', 10), ('round', 3), ('bevel', 3)):
            # Corner at (0, 0): a right angle (miter ratio 1.41) and a sharp one (ratio about 4). Scans go out along the bisector.
            for name, path, out in (('right', [(-30, 0), (0, 0), (0, 30)], (1, -1)), ('sharp', [(-30, -8), (0, 0), (-30, 8)], (1, 0))):
                n = 'join %s limit %d w%d %s' % (joint, limit, w, name)
                code += draw(path, w, 200, 200, joint=joint, limit=limit)
                for step in range(0, 3 * w, 5):
                    code += scan(n + ' +%d' % step, get_var('m'), 200 + out[0] * step, 200 + out[1] * step, *out)
                code += GONE
        frames.append(do_action(code))
    movie('strokes_caps_joins', frames + [do_action(trace_str('// Done') + STOP)], w=400, h=400)


# --- w1-avm1-captured-rules request 2 ------------------------------------------------------------------------------------
def curve_bounds():
    b = get_var('b')
    for v in (6, 7, 8):
        code = b''
        for stroke in (None, 0, 2, 10):
            for fill in (False, True):
                for name, start, curve in (('request', (80, 180), (20, 200, 50, 250)), ('arch', (0, 0), (50, 100, 100, 0))):
                    m = get_var('m')
                    code += set_var('m', call_method(get_var('_root'), 'createEmptyMovieClip', 'm1', 11, discard=False))
                    if stroke is not None: code += call_method(m, 'lineStyle', stroke)
                    if fill: code += call_method(m, 'beginFill', 255)
                    code += call_method(m, 'moveTo', *start) + call_method(m, 'curveTo', *curve)
                    if fill: code += call_method(m, 'endFill')
                    for method in ('getBounds', 'getRect'):
                        code += set_var('b', call_method(m, method, get_var('_root'), discard=False))
                        code += trace_expr('%s stroke %s fill %s %s ' % (name, stroke, fill, method), get_path('b', 'xMin'), ' ', get_path('b', 'xMax'),
                                           ' ', get_path('b', 'yMin'), ' ', get_path('b', 'yMax'))
                    code += trace_expr('  _width ', get_path('m', '_width'), ' _height ', get_path('m', '_height')) + GONE
        movie('curve_bounds_sv%d' % v, [do_action(code), do_action(trace_str('// Done') + STOP)], version=v, w=400, h=400)


# --- mouse probes (run_trace.py --mouse --type-after ready): what a button and a button-mode clip are picked on ----------
def button_record(states, char, depth, x, y):
    """UP = 1, OVER = 2, DOWN = 4, HIT = 8."""
    return struct.pack('<BHH', states, char, depth) + matrix_translate(x * 20, y * 20) + b'\x04'


def define_button2(char, records, actions):
    r = b''.join(records) + b'\0'
    a = b''.join(struct.pack('<HH', 0 if i == len(actions) - 1 else 5 + len(c), cond) + c + b'\0' for i, (cond, c) in enumerate(actions))
    return tag(34, struct.pack('<HBH', char, 0, 2 + len(r)) + r + a)


def where(what):
    return trace_expr(what + ' at ', get_path('_root', '_xmouse'), ',', get_path('_root', '_ymouse'))


def button_actions(name):
    return [(1, where(name + ' over')), (2, where(name + ' out')), (4, where(name + ' press'))]


def clip_handlers(name):
    c = get_var(name)
    return b''.join(set_member(c, h, func(where(name + ' ' + h))) for h in ('onRollOver', 'onRollOut', 'onPress'))


def mouse_movie(name, points, root, defs, code=b''):
    """Moves to each point, presses there, and goes to the empty corner (190, 190) in between."""
    import json
    events = [{'type': 'Wait'}] * 3
    for p in points:
        for pos, press in ((p, True), ((190, 190), False)):
            events += [{'type': 'MouseMove', 'pos': list(pos)}, {'type': 'Wait'}]
            if press: events += [{'type': 'MouseDown', 'pos': list(pos), 'btn': 'Left'}, {'type': 'Wait'}, {'type': 'MouseUp', 'pos': list(pos), 'btn': 'Left'}, {'type': 'Wait'}]
    movie(name, [root + do_action(code + trace_str('ready') + STOP)], ticks=6 * len(points) + 6, prefix=defs)
    (HERE / name / 'input.json').write_text('[\n' + ',\n'.join('  ' + json.dumps(e) for e in events) + '\n]\n')


RECT = define_shape_rect(1, 20, 20)


def button_hit_union():
    # HIT: a square at (0, 0), one at (50, 0), a sprite at (0, 50) of two squares 40 px apart. Button at (10, 10), UP state 1 square.
    pair = define_sprite(2, [place_object2(1, 1, tx=0, ty=0) + place_object2(2, 1, tx=800, ty=0)])
    b = define_button2(3, [button_record(7, 1, 1, 0, 0), button_record(8, 1, 1, 0, 0), button_record(8, 1, 2, 50, 0), button_record(8, 2, 3, 0, 50)],
                       button_actions('button'))
    mouse_movie('button_hit_union', [(20, 20), (45, 20), (70, 20), (20, 70), (45, 70), (60, 70)], place_object2(5, 3, 'b', 200, 200), RECT + pair + b)


def button_hit_odd_records():
    # HIT of the first button: a sprite with a mask (a square at (0, 0), clip depth 2) over a square at (10, 0): is x 10..20 hit, 0..10, 20..30?
    mask = tag(26, struct.pack('<BHH', 0x46, 1, 1) + matrix_translate(0, 0) + struct.pack('<H', 2))
    masked = define_sprite(2, [mask + place_object2(2, 1, tx=200, ty=0)])
    b1 = define_button2(3, [button_record(7, 1, 1, 0, 0), button_record(8, 2, 1, 0, 0)], button_actions('masked'))
    # HIT of the second: another button at (50, 0), whose own HIT square is at (0, 30) and UP square at (0, 0).
    inner = define_button2(4, [button_record(7, 1, 1, 0, 0), button_record(8, 1, 1, 0, 30)], button_actions('inner'))
    b2 = define_button2(5, [button_record(7, 1, 1, 0, 0), button_record(8, 4, 1, 50, 0)], button_actions('nested'))
    mouse_movie('button_hit_odd_records', [(15, 20), (25, 20), (35, 20), (20, 110), (70, 110), (70, 140), (20, 140)],
                place_object2(5, 3, 'b1', 200, 200) + place_object2(6, 5, 'b2', 200, 2000), RECT + masked + inner + b1 + b2)


def clip_pick():
    # Clip c at (10, 10): squares at (0, 0) and (40, 0), an invisible clip at (80, 0), a button at (0, 50) with its HIT square at (40, 50).
    # Clip d at (10, 120): two squares behind a mask set by setMask that shows only the first.
    square = define_sprite(2, [place_object2(1, 1, tx=0, ty=0)])
    b = define_button2(3, [button_record(7, 1, 1, 0, 0), button_record(8, 1, 1, 40, 0)], button_actions('button in c'))
    c = define_sprite(4, [place_object2(1, 1, tx=0, ty=0) + place_object2(2, 1, tx=800, ty=0) + place_object2(3, 2, 'hidden', 1600, 0)
                          + place_object2(4, 3, 'b', 0, 1000)])
    d = define_sprite(5, [place_object2(1, 1, tx=0, ty=0) + place_object2(2, 1, tx=800, ty=0)])
    code = clip_handlers('c') + clip_handlers('d') + set_member(get_path('c', 'hidden'), '_visible', False)
    code += call_method(get_var('d'), 'setMask', get_var('m'))
    mouse_movie('clip_pick', [(20, 20), (40, 20), (60, 20), (100, 20), (20, 70), (60, 70), (20, 130), (60, 130)],
                place_object2(1, 4, 'c', 200, 200) + place_object2(2, 5, 'd', 200, 2400) + place_object2(3, 2, 'm', 200, 2400), RECT + square + b + c + d, code)


for build in (button_hit_union, button_hit_odd_records, clip_pick, hidden_clip, on_scroller, on_unload, strokes_slopes, strokes_caps_joins, curve_bounds): build()
