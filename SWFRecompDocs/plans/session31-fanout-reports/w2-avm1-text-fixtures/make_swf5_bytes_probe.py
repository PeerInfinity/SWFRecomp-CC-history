#!/usr/bin/env python3
"""How SWF 5 byte strings look outside gnash's String.as.
Writes <out dir>/test.swf plus the three data files it loads (put them next to the SWF).
A. trace / length / ord / charCodeAt of literals: C3 B6 (UTF-8), E9 (cp1252), E9 C3 B6 (mixed), 80, 81.
B. chr and String.fromCharCode of 128, 153, 246, 256, 865.
C. toUpperCase / toLowerCase of E9 and C3 A9.
D. For the SCREENSHOT (SWF 5 has no textWidth): device-font fields, top to bottom, holding C3 B6, F6, "xx", C3 and B6.
   Does the first show one character or two?
E. loadVariables and XML.load of a UTF-8 file, a cp1252 file and a UTF-8 file with BOM: trace and length.
Usage: make_swf5_bytes_probe.py <avm1asm.py dir> <out dir> [swf version, default 5]
"""
import os
import struct
import sys
sys.path.insert(0, sys.argv[1])
import avm1asm as A  # noqa


def raw(b): return b'\x96' + struct.pack('<H', len(b) + 2) + b'\0' + b + b'\0'


def show(label, code): return A.trace_concat(label + ': ', code)


def meth(obj, name, *args):
    return A.push(*(list(reversed(args)) + [len(args)])) + obj + A.push(name) + A.CALLM


ORD, CHR = A.op(0x32), A.op(0x33)
sc = b''
for lab, b in (('C3B6', b'\xc3\xb6'), ('E9', b'\xe9'), ('E9C3B6', b'\xe9\xc3\xb6'), ('80', b'\x80'), ('81', b'\x81')):
    sc += show('A ' + lab, raw(b)) + raw(b) + A.TRACE + show('A len', raw(b) + A.push('length') + A.GETMEM)
    sc += show('A ord', raw(b) + ORD) + show('A cca0', meth(raw(b), 'charCodeAt', 0)) + show('A cca1', meth(raw(b), 'charCodeAt', 1))
for n in (128, 153, 246, 256, 865):
    sc += show('B chr %d' % n, A.push(n) + CHR) + show('B ord chr %d' % n, A.push(n) + CHR + ORD)
    sc += show('B fcc %d' % n, meth(A.get('String'), 'fromCharCode', n))
    sc += show('B ord fcc %d' % n, meth(A.get('String'), 'fromCharCode', n) + ORD)
for lab, b in (('E9', b'\xe9'), ('C9', b'\xc9'), ('C3A9', b'\xc3\xa9'), ('C389', b'\xc3\x89')):
    sc += show('C up ' + lab, meth(raw(b), 'toUpperCase')) + show('C low ' + lab, meth(raw(b), 'toLowerCase'))


def edittext(cid, text):
    b = struct.pack('<H', cid) + A.rect(0, 4000, 0, 600) + bytes([0x80 | 0x04, 0x10 | 0x20])
    return A.tag(37, b + b'\0\0\0\xff' + b'\0' + struct.pack('<HHHh', 0, 0, 0, 0) + b'f%d\0' % cid + text + b'\0')


defs, fr = b'', b''
for i, t in enumerate((b'\xc3\xb6', b'\xf6', b'xx', b'\xc3', b'\xb6')):
    defs += edittext(2 + i, t)
    fr += A.place(1 + i, 2 + i, 't%d' % i, 0, 600 * i)
files = (('utf8', 'ö€'.encode('utf-8')), ('cp1252', b'\xf6\x80'), ('bom', b'\xef\xbb\xbf' + 'ö'.encode('utf-8')))
for n, b in files:
    open(os.path.join(sys.argv[2], n + '.txt'), 'wb').write(b'x=1&v_%s=' % n.encode() + b + b'&done_%s=1' % n.encode())
    open(os.path.join(sys.argv[2], n + '.xml'), 'wb').write((b'\xef\xbb\xbf<a>' + b[3:] if n == 'bom' else b'<a>' + b) + b'</a>')
    sc += A.push(n + '.txt', '_root') + A.op(0x9a, b'\xc0')
    sc += A.push('x_' + n, 0, 'XML') + A.NEWOBJ + A.SETVAR + A.push(n + '.xml', 1) + A.get('x_' + n) + A.push('load') + A.CALLM + A.POP
late = b''
for n, _ in files:
    late += show('E vars ' + n, A.get('v_' + n)) + show('E vars len ' + n, A.get('v_%s.length' % n))
    late += show('E xml ' + n, A.get('x_' + n)) + show('E xml n ' + n, A.get('x_%s.childNodes.length' % n))
    late += show('E xml text ' + n, A.get('x_%s.lastChild.firstChild.nodeValue' % n))
    late += show('E xml len ' + n, A.get('x_%s.lastChild.firstChild.nodeValue.length' % n))
v = int(sys.argv[3]) if len(sys.argv) > 3 else 5
open(os.path.join(sys.argv[2], 'test.swf'), 'wb').write(
    A.swf(v, defs, [fr + A.doaction(sc)] + [b''] * 8 + [A.doaction(late + A.STOP)], 400, 400))
