#!/usr/bin/env python3
"""TextSnapshot points no Flash capture covers yet.
A. getSelectedText(true) when the selection skips characters, across two static texts.
B. getTextRunInfo of a DefineText2 with alpha 0x80, and of a text placed scaled by 2.
C. hitTestTextNearPos: on a glyph, between glyphs, beside the line with closeDist 0 / 5 / 50.
One DefineFont2 with the square glyph "I" (advance 800/1024, ascent 800, descent 200).
Usage: make_textsnapshot_probe.py <avm1asm.py dir> <out.swf> [swf version, default 7]
"""
import struct
import sys
sys.path.insert(0, sys.argv[1])
import avm1asm as A  # noqa


def font2(fid):
    f = lambda v, n: format(v & ((1 << n) - 1), '0%db' % n)
    nb = 11
    bits = '00010000' '0' '0' '0' '1' '0' '1' + f(nb, 5) + f(100, nb) + f(-700, nb) + '1'
    for dx, dy in ((300, 0), (0, 700), (-300, 0), (0, -700)):
        bits += '11' + f(nb - 2, 4) + '0' + ('0' + f(dx, nb) if dx else '1' + f(dy, nb))
    bits += '000000'
    bits += '0' * (-len(bits) % 8)
    g = int(bits, 2).to_bytes(len(bits) // 8, 'big')
    b = struct.pack('<HBBB', fid, 0x80, 1, 3) + b'Reg' + struct.pack('<HHH', 1, 4, 4 + len(g)) + g + b'I'
    b += struct.pack('<HHhh', 800, 200, 0, 800) + A.rect(100, 400, -700, 0) + struct.pack('<H', 0)
    return A.tag(48, b)


def text(cid, lines, alpha=None):
    """lines: [(x, y, height, count)] twips; one record each."""
    b = struct.pack('<H', cid) + A.rect(0, 4000, 0, 2000) + b'\0' + bytes([1, 11])
    for x, y, h, n in lines:
        b += bytes([0x8f]) + struct.pack('<H', 1) + b'\x11\x22\x33' + (b'' if alpha is None else bytes([alpha]))
        b += struct.pack('<hhH', x, y, h) + bytes([n])
        bits = ('0' + format(800 * h // 1024, '011b')) * n
        bits += '0' * (-len(bits) % 8)
        b += int(bits, 2).to_bytes(len(bits) // 8, 'big')
    return A.tag(11 if alpha is None else 33, b + b'\0')


def call(meth, *args):
    return A.push(*reversed(args), len(args)) + A.get('ts') + A.push(meth) + A.CALLM if args else \
        A.push(0) + A.get('ts') + A.push(meth) + A.CALLM


def show(label, code): return A.trace_concat(label + ': ', code)


sc = A.push('ts', 0) + A.get('_root') + A.push('getTextSnapshot') + A.CALLM + A.SETVAR
sc += show('count', call('getCount')) + show('text nl', call('getText', 0, 99, True))
for label, ranges in (('0-2 + 3-4', ((0, 2), (3, 4))), ('last of A + first of B', ((3, 5),)),
                      ('0-1 + 5-6', ((0, 1), (5, 6))), ('all', ((0, 99),))):
    sc += call('setSelected', 0, 99, False) + A.POP
    for a, b in ranges:
        sc += call('setSelected', a, b, True) + A.POP
    sc += show('A ' + label + ' nl', call('getSelectedText', True)) + show('A ' + label, call('getSelectedText', False))
for i in (0, 4, 8):
    for k in ('indexInRun', 'color', 'height', 'matrix_a', 'matrix_d', 'matrix_tx', 'matrix_ty', 'corner0x', 'corner0y',
              'corner2x', 'corner2y', 'selected', 'font'):
        sc += show('B %d %s' % (i, k), call('getTextRunInfo', i, i) + A.push(0) + A.GETMEM + A.push(k) + A.GETMEM)
for x, y, d in ((13, 25, 0), (13, 25, 5), (24, 25, 0), (24, 25, 5), (5, 25, 0), (5, 25, 5), (5, 25, 50),
                (13, 2, 0), (13, 2, 50), (300, 300, 0), (300, 300, 50)):
    sc += show('C %d,%d,%d' % (x, y, d), call('hitTestTextNearPos', x, y, d))
    sc += show('C %d,%d' % (x, y), call('hitTestTextNearPos', x, y)) if d == 0 else b''
defs = font2(1) + text(2, [(200, 600, 400, 4)]) + text(3, [(200, 1200, 400, 4)], 0x80) + text(4, [(0, 400, 400, 4)])


def place2x(depth, cid, x, y):
    f = lambda v, n: format(v & ((1 << n) - 1), '0%db' % n)
    bits = '1' + f(19, 5) + f(2 << 16, 19) * 2 + '0' + f(13, 5) + f(x, 13) + f(y, 13)
    bits += '0' * (-len(bits) % 8)
    return A.tag(26, b'\x06' + struct.pack('<HH', depth, cid) + int(bits, 2).to_bytes(len(bits) // 8, 'big'))


fr = place2x(3, 4, 200, 1600) + A.tag(26, b'\x06' + struct.pack('<HH', 1, 2) + b'\0') \
    + A.tag(26, b'\x06' + struct.pack('<HH', 2, 3) + b'\0') + A.doaction(sc)
open(sys.argv[2], 'wb').write(A.swf(int(sys.argv[3]) if len(sys.argv) > 3 else 7, defs, [fr], 400, 400))
