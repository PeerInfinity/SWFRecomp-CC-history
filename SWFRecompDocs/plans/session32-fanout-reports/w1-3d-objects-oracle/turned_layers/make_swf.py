#!/usr/bin/env python3
"""Turned (3D) objects under a filter, a mask, cacheAsBitmap, alpha, a blend mode, in
BitmapData.draw, and with a perspectiveProjection set by the script.

Usage: make_swf.py [out.swf]   Hand-assembled ABC (no mxmlc needed): class Test extends
Sprite, all work in its constructor. Stage 700 x 560, 5 x 4 cells of 140 x 140. A "card"
is a 64 x 64 checker of 16 px squares; every turned one has rotationY = 45 unless stated.

 0 card (control)            1 BlurFilter(8, 8)         2 DropShadowFilter
 3 masked by a flat circle   4 cacheAsBitmap            5 alpha .5, two overlapping squares
 6 turned sprite, child with GlowFilter                 7 turned sprite, child with a mask
 8 turned sprite: own square, a child turned about X, a flat square over it
 9 turned sprite with scrollRect (8, 8, 40, 40)        10 blendMode multiply on a yellow square
11 a turned square masks a flat card                   12 16 px card, scaleX = scaleY = 4
13 16 px card in a parent of scale 4                   14 BitmapData.draw(turned card)
15 BitmapData.draw(sprite holding a turned card)       16 parent with fieldOfView 120
17 parent with projectionCenter at the cell's corner   18 opaqueBackground
19 z = -250, rotationX = 80 (partly behind the eye?)
Trace: bounds of 0, 1, 12, 13, 16, 17, 19 on the stage, and width / height. 20, 21: the
size of a turned Shape and TextField that were never put on the stage.
"""
import os
import struct
import sys

NS = ['', 'flash.display', 'flash.geom', 'flash.filters', 'flash.text']


def u30(v):
    out = bytearray()
    while True:
        b = v & 0x7F
        v >>= 7
        if not v:
            return bytes(out + bytes([b]))
        out.append(b | 0x80)


class Abc:
    def __init__(self):
        self.strings, self.names, self.ints, self.doubles = [None], [None], [None], [None]

    def idx(self, pool, v):
        if v not in pool:
            pool.append(v)
        return pool.index(v)


class Code:
    def __init__(self, abc):
        self.abc, self.b, self.next = abc, bytearray(), 1

    def op(self, *bs): self.b += bytes(bs)
    def n(self, op, name): self.op(op); self.b += u30(self.abc.idx(self.abc.names, name))

    def push(self, v):
        a = self.abc
        if v is None: self.op(0x20)
        elif isinstance(v, bool): self.op(0x26 if v else 0x27)
        elif isinstance(v, str): self.op(0x2c); self.b += u30(a.idx(a.strings, v))
        elif isinstance(v, float) or v >= 1 << 31: self.op(0x2f); self.b += u30(a.idx(a.doubles, float(v)))
        elif isinstance(v, int): self.op(0x2d); self.b += u30(a.idx(a.ints, v))

    def get(self, i):
        if i == 0: self.op(0xd0)
        else: self.op(0x62); self.b += u30(i)

    def arg(self, v): v() if callable(v) else self.push(v)

    def new(self, cls, *args):
        """new cls(args) -> a fresh local"""
        self.n(0x5d, cls)
        for v in args: self.arg(v)
        self.n(0x4a, cls); self.b += u30(len(args))
        r = self.next; self.next += 1
        self.op(0x63); self.b += u30(r)
        return r

    def set(self, o, prop, v):
        path = prop.split('.')
        self.get(o)
        for p in path[:-1]: self.n(0x66, p)
        self.arg(v); self.n(0x61, path[-1])

    def call(self, o, path, *args):
        path = path.split('.')
        self.get(o)
        for p in path[:-1]: self.n(0x66, p)
        for v in args: self.arg(v)
        self.n(0x4f, path[-1]); self.b += u30(len(args))

    def ref(self, o): return lambda: self.get(o)

    def array(self, o):
        def f(): self.get(o); self.op(0x56, 1)
        return f

    def trace(self, *parts):
        self.n(0x5d, 'trace')
        for v in parts: self.arg(v)
        self.n(0x4f, 'trace'); self.b += u30(len(parts))

    def prop(self, o, p):
        def f(): self.get(o); self.n(0x66, p)
        return f

    def bounds(self, o):
        def f(): self.get(o); self.get(0); self.n(0x46, 'getBounds'); self.b += u30(1)
        return f


def scene(c):
    def rect(o, col, x, y, w, h):
        c.call(o, 'graphics.beginFill', col); c.call(o, 'graphics.drawRect', x, y, w, h); c.call(o, 'graphics.endFill')

    def card(size=16, cls='Shape', at=0):
        s = c.new(cls)
        for i in range(16):
            rect(s, 0x3060c0 if (i + i // 4) % 2 else 0xf0c030, at + i % 4 * size, at + i // 4 * size, size, size)
        return s

    def place(o, i, turn=True, dx=38, dy=38, parent=0):
        c.set(o, 'x', i % 5 * 140 + dx); c.set(o, 'y', i // 5 * 140 + dy)
        if turn: c.set(o, 'rotationY', 45)
        c.call(parent, 'addChild', c.ref(o))

    def said(i, o):
        c.trace(i, c.prop(o, 'width'), c.prop(o, 'height'), c.bounds(o))

    s = card(); place(s, 0); said(0, s)
    s = card(); f = c.new('BlurFilter', 8, 8); c.set(s, 'filters', c.array(f)); place(s, 1); said(1, s)
    s = card(); f = c.new('DropShadowFilter', 6, 45, 0, 1, 4, 4); c.set(s, 'filters', c.array(f)); place(s, 2)
    s = card(); place(s, 3); m = c.new('Shape'); c.call(m, 'graphics.beginFill', 0); c.call(m, 'graphics.drawCircle', 32, 32, 22)
    place(m, 3, False); c.set(s, 'mask', c.ref(m))
    s = card(); c.set(s, 'cacheAsBitmap', True); place(s, 4)
    s = c.new('Shape'); rect(s, 0xff0000, 0, 0, 40, 40); rect(s, 0x0000ff, 20, 20, 44, 44); c.set(s, 'alpha', .5); place(s, 5)
    s = c.new('Sprite'); k = card(); f = c.new('GlowFilter', 0xff0000, 1, 8, 8, 2); c.set(k, 'filters', c.array(f)); c.call(s, 'addChild', c.ref(k)); place(s, 6)
    s = c.new('Sprite'); k = card(); m = c.new('Shape'); c.call(m, 'graphics.beginFill', 0); c.call(m, 'graphics.drawCircle', 32, 32, 22)
    c.call(s, 'addChild', c.ref(k)); c.call(s, 'addChild', c.ref(m)); c.set(k, 'mask', c.ref(m)); place(s, 7)
    s = c.new('Sprite'); rect(s, 0x80d0a0, 0, 0, 64, 64); k = card(); c.set(k, 'rotationX', 50); c.call(s, 'addChild', c.ref(k))
    k = c.new('Shape'); rect(k, 0xc00000, 20, 5, 20, 30); c.call(s, 'addChild', c.ref(k)); place(s, 8)
    s = card(cls='Sprite'); r = c.new('Rectangle', 8, 8, 40, 40); c.set(s, 'scrollRect', c.ref(r)); place(s, 9)
    s = c.new('Shape'); rect(s, 0xffff00, 0, 0, 64, 64); place(s, 10, False); s = card(); c.set(s, 'blendMode', 'multiply'); place(s, 10, dx=50, dy=50)
    s = card(); place(s, 11, False); m = c.new('Shape'); rect(m, 0, 8, 8, 48, 48); place(m, 11); c.set(s, 'mask', c.ref(m))
    s = card(4); c.set(s, 'scaleX', 4); c.set(s, 'scaleY', 4); place(s, 12); said(12, s)
    p = c.new('Sprite'); c.set(p, 'scaleX', 4); c.set(p, 'scaleY', 4); place(p, 13, False)
    s = card(4); c.set(s, 'rotationY', 45); c.call(p, 'addChild', c.ref(s)); said(13, s)
    for i in (14, 15):
        s = card(); c.set(s, 'rotationY', 45); src = s
        if i == 15: src = c.new('Sprite'); c.call(src, 'addChild', c.ref(s))
        b = c.new('BitmapData', 64, 64, False, 0xd0d0d0); c.call(b, 'draw', c.ref(src)); s = c.new('Bitmap', c.ref(b)); place(s, i, False)
    for i in (16, 17):
        p = c.new('Sprite'); pp = c.new('PerspectiveProjection')
        if i == 16: c.set(pp, 'fieldOfView', 120)
        else: pt = c.new('Point', 0, 0); c.set(pp, 'projectionCenter', c.ref(pt))
        place(p, i, False); c.set(p, 'transform.perspectiveProjection', c.ref(pp))
        s = card(); c.set(s, 'rotationY', 45); c.call(p, 'addChild', c.ref(s)); said(i, s)
    s = c.new('Shape'); c.call(s, 'graphics.beginFill', 0xc00000); c.call(s, 'graphics.drawCircle', 32, 32, 32)
    c.set(s, 'opaqueBackground', 0x80d0a0); place(s, 18)
    s = card(); c.set(s, 'z', -250); place(s, 19, False); c.set(s, 'rotationX', 80); said(19, s)
    s = card(); c.set(s, 'rotationY', 45); c.set(s, 'z', 100); c.trace(20, c.prop(s, 'width'), c.prop(s, 'height'))
    s = c.new('TextField'); c.set(s, 'rotationY', 45); c.set(s, 'z', 100); c.trace(21, c.prop(s, 'width'), c.prop(s, 'height'))
    c.trace('ok')


def build_abc():
    abc = Abc()
    for _ in range(2):                       # the second pass has every pool complete
        c = Code(abc)
        c.op(0xd0, 0x30, 0xd0, 0x49, 0)      # getlocal0 pushscope getlocal0 constructsuper
        scene(c)
        c.op(0x47)
        s = Code(abc)                        # script: class Test extends Sprite
        s.op(0xd0, 0x30, 0x65, 0)
        s.n(0x60, 'Sprite'); s.op(0x30); s.n(0x60, 'Sprite'); s.op(0x58, 0, 0x1d); s.n(0x68, 'Test'); s.op(0x47)
    for n in abc.names[1:] + NS: abc.idx(abc.strings, n)
    test_q = len(abc.names)
    o = bytearray(struct.pack('<HH', 16, 46))
    o += u30(len(abc.ints)) + b''.join(u30(v & 0xFFFFFFFF) for v in abc.ints[1:]) + u30(0)
    o += u30(len(abc.doubles)) + b''.join(struct.pack('<d', v) for v in abc.doubles[1:])
    o += u30(len(abc.strings))
    for t in abc.strings[1:]: o += u30(len(t.encode())) + t.encode()
    o += u30(len(NS) + 1) + b''.join(b'\x16' + u30(abc.strings.index(n)) for n in NS)
    o += u30(2) + u30(len(NS)) + b''.join(u30(i + 1) for i in range(len(NS)))
    o += u30(test_q + 2)
    for n in abc.names[1:]: o += b'\x09' + u30(abc.strings.index(n)) + u30(1)
    o += b'\x07' + u30(1) + u30(abc.strings.index('Test')) + b'\x07' + u30(2) + u30(abc.strings.index('Sprite'))
    o += u30(3) + bytes([0, 0, 0, 0]) * 3 + u30(0)                 # methods; no metadata
    o += u30(1) + u30(test_q) + u30(test_q + 1) + bytes([1, 0, 2, 0])   # sealed, iinit = method 2
    o += bytes([1, 0])                                             # cinit = method 1
    o += u30(1) + bytes([0, 1]) + u30(test_q) + bytes([4, 0, 0])   # script: slot of class 0
    o += u30(3)
    for m, stack, loc, scope, code in ((0, 4, 1, 6, s.b), (1, 1, 1, 6, b'\xd0\x30\x47'), (2, 16, c.next, 12, c.b)):
        o += u30(m) + u30(stack) + u30(loc) + u30(0) + u30(scope) + u30(len(code)) + code + bytes([0, 0])
    return bytes(o)


def tag(code, p):
    return struct.pack('<HI', (code << 6) | 63, len(p)) + p


def rect_bits(w, h):
    bits = format(16, '05b') + ''.join(format(v, '016b') for v in (0, w * 20, 0, h * 20))
    bits += '0' * (-len(bits) % 8)
    return int(bits, 2).to_bytes(len(bits) // 8, 'big')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test.swf')
    body = rect_bits(700, 560) + struct.pack('<HH', 24 << 8, 1)
    body += tag(69, struct.pack('<I', 8)) + tag(9, b'\xff\xff\xff')
    body += tag(82, struct.pack('<I', 1) + b'turned\0' + build_abc()) + tag(76, struct.pack('<HH', 1, 0) + b'Test\0') + tag(1, b'') + tag(0, b'')
    open(out, 'wb').write(b'FWS' + bytes([14]) + struct.pack('<I', 8 + len(body)) + body)
