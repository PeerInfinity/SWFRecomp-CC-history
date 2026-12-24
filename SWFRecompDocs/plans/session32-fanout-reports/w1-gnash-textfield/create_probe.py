#!/usr/bin/env python3
"""Flash probe for w1-gnash-textfield: AVM1 text-field rules the captures leave open.

Usage (repo root): python3 create_probe.py   -> writes probe_v6.swf, probe_v7.swf, probe_v8.swf here.
The embedded font is the DefineFont2/3 tag of regression/avm1_embed_smalltext_textwidth_v6/test.swf.
"""
import pathlib
import struct
import sys
import zlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'ruffle-tests').is_dir())
REG = ROOT / 'ruffle-tests/tests/swfs/regression'
sys.path.insert(0, str(REG / '_lib'))
from avm1asm import *  # noqa
from avm1asm import _rec  # noqa


def font_tag():
    """(whole tag bytes, font name) of the first DefineFont2/3 in the fixture."""
    b = (REG / 'avm1_embed_smalltext_textwidth_v6/test.swf').read_bytes()
    if b[:3] == b'CWS':
        b = b[:8] + zlib.decompress(b[8:])
    p = 8 + (5 + 4 * (b[8] >> 3) + 7) // 8 + 4
    while p < len(b):
        start = p
        head, = struct.unpack_from('<H', b, p)
        p += 2
        code, size = head >> 6, head & 63
        if size == 63:
            size, = struct.unpack_from('<I', b, p)
            p += 4
        if code in (48, 75):
            return b[start:p + size], b[p + 5:p + 5 + b[p + 4]].rstrip(b'\0').decode('latin-1')
        p += size
    raise SystemExit('no font')


FONT, FONT_NAME = font_tag()
depth = [10]


def field(name, w=100):
    depth[0] += 1
    return call_method(get_var('this'), 'createTextField', name, depth[0], 20, 30, w, 50)


def put(name, prop, value):
    return set_member(get_var(name), prop, value)


def show(label, name, *props):
    parts = [label]
    for p in props:
        parts += [' ' + p + '=', get_path(name, p)]
    return trace_expr(*parts)


BOX = ('_x', '_width', '_height', 'textWidth', 'textHeight')


def section_autosize():
    out = b''
    for kind in ('device', 'embed'):
        for typ in ('dynamic', 'input'):
            for mode in ('left', 'center', 'right'):
                n = '_'.join((kind, typ, mode))
                out += field(n)
                if kind == 'embed':
                    out += set_var('fmt', push(0, 'TextFormat') + _rec(0x40))
                    out += set_member(get_var('fmt'), 'font', FONT_NAME)
                    out += call_method(get_var(n), 'setNewTextFormat', get_var('fmt'))
                    out += put(n, 'embedFonts', True)
                out += put(n, 'type', typ) + put(n, 'text', 'Hello') + put(n, 'autoSize', mode)
                out += show(n, n, *BOX)
    # does a later type change resize the field?
    out += field('late') + put('late', 'text', 'Hello') + put('late', 'autoSize', 'left')
    out += show('late dynamic', 'late', *BOX) + put('late', 'type', 'input') + show('late input', 'late', *BOX)
    return out


def section_wrap():
    out = b''
    for i, text in enumerate(('o', 'o ', 'o   ', 'o w', 'o   w', 'll w', 'llo  w', 'Hello world')):
        n = 'wrap%d' % i
        out += field(n, 10) + put(n, 'wordWrap', True) + put(n, 'text', text)
        out += show('wrap [' + text + ']', n, 'textWidth', 'textHeight', 'maxscroll')
    return out


def section_replacesel():
    out = field('sel')
    for label, args in (('none', ()), ('empty', ('',)), ('undefined', (get_var('nothing'),)), ('null', (None,))):
        for a, b in ((2, 5), (3, 3)):
            out += put('sel', 'text', 'New text')
            out += call_method(get_var('Selection'), 'setFocus', get_var('sel'))
            out += call_method(get_var('Selection'), 'setSelection', a, b)
            out += call_method(get_var('sel'), 'replaceSel', *args)
            out += trace_expr('replaceSel ' + label + ' %d-%d [' % (a, b), get_path('sel', 'text'), '] ',
                              call_method(get_var('Selection'), 'getBeginIndex', discard=False), '-',
                              call_method(get_var('Selection'), 'getEndIndex', discard=False))
    return out


def section_parent():
    out = trace_expr('root before ', get_path('_root', '_parent'), ' ', get_var('_parent'))
    out += set_var('_parent', 'bare') + trace_expr('root bare ', get_path('_root', '_parent'), ' ', get_var('_parent'))
    out += set_member(get_var('_root'), '_parent', 'member')
    out += trace_expr('root member ', get_path('_root', '_parent'), ' ', get_var('_parent'))
    out += call_method(get_var('this'), 'createEmptyMovieClip', 'clip', 900)
    out += set_member(get_var('clip'), '_parent', 'member') + trace_expr('clip member ', get_path('clip', '_parent'))
    return out


def section_bounds():
    out = field('box') + put('box', 'getBounds', get_path('MovieClip', 'prototype', 'getBounds'))
    out += put('box', 'text', 'Hello')
    for label, extra in (('plain', b''), ('scaled', put('box', '_xscale', 200)), ('rotated', put('box', '_rotation', 90))):
        out += extra
        for target in ('_root', 'box'):
            out += set_var('b', call_method(get_var('box'), 'getBounds', get_var(target), discard=False))
            out += show('bounds ' + label + ' in ' + target, 'b', 'xMin', 'yMin', 'xMax', 'yMax')
    return out


def section_typeof():
    out = field('ref') + set_var('soft', get_var('ref'))
    out += trace_expr('typeof live ', get_var('soft') + TYPEOF)
    out += call_method(get_var('ref'), 'removeTextField')
    out += trace_expr('typeof removed ', get_var('soft') + TYPEOF)
    out += field('ref') + trace_expr('typeof field again ', get_var('soft') + TYPEOF)
    return out


for version in (6, 7, 8):
    depth[0] = 10
    frames = [do_action(s()) for s in (section_autosize, section_wrap, section_replacesel,
                                       section_parent, section_bounds, section_typeof)]
    frames[-1] = frames[-1] + do_action(trace_str('done') + STOP)
    swf_file(HERE / ('probe_v%d.swf' % version), frames, version=version, prefix=FONT)
