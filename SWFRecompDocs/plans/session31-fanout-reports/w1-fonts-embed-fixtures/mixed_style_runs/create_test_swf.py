#!/usr/bin/env python3
"""avm1_embed_font_style_swf8: which text an embedFonts field shows when the SWF
embeds a face only in ANOTHER style (SWF 8 and below: exact style, no fallback).

fonts/embed_name_font_info_brute_force pins fields in ONE style. This probe pins the
mixed cases: a <b> run inside regular text, a ranged setTextFormat, and a tag field
whose own face is bold only. One DefineFont2 glyph "I" (advance 800/1024), size 20.
"Reg" is embedded regular only, "Bld" bold only.
Usage: create_test_swf.py <out.swf> [swf version, default 8]
"""
import os
import struct
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import avm1asm as A  # noqa


def rect(*v): return A.rect(*v)


def font2(fid, name, bold):
    # square glyph, 100..400 x -700..0
    bits = '0001' '0000' '0' '0' '0' '1' '0' '1'
    nb = 11
    f = lambda v, n: format(v & ((1 << n) - 1), '0%db' % n)
    bits += f(nb, 5) + f(100, nb) + f(-700, nb) + '1'
    for dx, dy in ((300, 0), (0, 700), (-300, 0), (0, -700)):
        bits += '11' + f(nb - 2, 4) + '0' + ('0' + f(dx, nb) if dx else '1' + f(dy, nb))
    bits += '000000'
    bits += '0' * (-len(bits) % 8)
    glyph = int(bits, 2).to_bytes(len(bits) // 8, 'big')
    b = struct.pack('<HBBB', fid, 0x80 | bold, 1, len(name)) + name.encode()
    b += struct.pack('<HHH', 1, 4, 4 + len(glyph)) + glyph + b'I'
    b += struct.pack('<HHhh', 800, 200, 0, 800) + rect(100, 400, -700, 0) + struct.pack('<H', 0)
    return A.tag(48, b)


def edittext(cid, fid, html, text):
    b = struct.pack('<H', cid) + rect(0, 4000, 0, 600)
    b += bytes([0x80 | 0x04 | 0x01, 0x01 | 0x10 | 0x20 | (0x02 if html else 0)])
    b += struct.pack('<HH', fid, 400) + b'\0\0\0\xff' + bytes([0]) + struct.pack('<HHHh', 0, 0, 0, 0)
    return A.tag(37, b + A.s('') + A.s(text))


def setm(t, k, v): return A.get(t) + A.push(k, v) + A.SETMEM


def fmt(name, bold=None):
    c = A.push(20, name, 2, 'TextFormat') + A.NEWOBJ
    return c if bold is None else c + A.op(0x4c) + A.push('bold', bold) + A.SETMEM


def with_fmt(t, meth, f, *pre):
    return f + (A.push(*reversed(pre)) if pre else b'') + A.push(len(pre) + 1) + A.get(t) + A.push(meth) + A.CALLM + A.POP


y = [0]


def field(n):
    y[0] += 30
    return (A.push(30, 200, y[0], 0, y[0], n, 6) + A.get('_root') + A.push('createTextField') + A.CALLM + A.POP
            + setm(n, 'embedFonts', True))


def show(label, t): return A.trace_concat(label + ': ', A.get(t + '.textWidth'))


def html(n, h): return field(n) + setm(n, 'html', True) + setm(n, 'htmlText', '<font face="Reg" size="20">' + h + '</font>') + show(h, n)


def plain(n, name, bold, label):
    return field(n) + with_fmt(n, 'setNewTextFormat', fmt(name, bold)) + setm(n, 'text', 'IIII') + show(label, n)


sc = (plain('a', 'Reg', None, 'Reg') + plain('b', 'Reg', True, 'Reg bold')
      + plain('c', 'Bld', None, 'Bld') + plain('d', 'Bld', True, 'Bld bold')
      + html('e', 'IIII') + html('f', '<b>IIII</b>') + html('g', '<b>II</b>II') + html('h', 'II<b>II</b>')
      + plain('i', 'Reg', None, 'range before') + with_fmt('i', 'setTextFormat', fmt('Reg', True), 0, 2)
      + show('range 0-2 bold', 'i')
      + plain('j', 'Reg', None, 'whole before') + with_fmt('j', 'setTextFormat', fmt('Reg', True))
      + show('whole bold', 'j')
      + show('tag Bld plain', 's1') + show('tag Bld html', 's2')
      + setm('s2', 'htmlText', 'IIII') + show('tag Bld html, set again', 's2')
      + with_fmt('s1', 'setNewTextFormat', fmt('Bld')) + setm('s1', 'text', 'IIII') + show('tag Bld, format without bold', 's1')
      + show('tag Reg html bold', 's3'))
defs = (font2(1, 'Reg', 0) + font2(2, 'Bld', 1) + edittext(5, 2, 0, 'IIII') + edittext(6, 2, 1, 'IIII')
        + edittext(7, 1, 1, '<b>IIII</b>'))
fr = A.place(1001, 5, 's1', 0, 400) + A.place(1002, 6, 's2', 0, 430) + A.place(1003, 7, 's3', 0, 460) + A.doaction(sc)
open(sys.argv[1], 'wb').write(A.swf(int(sys.argv[2]) if len(sys.argv) > 2 else 8, defs, [fr], 400, 500))
