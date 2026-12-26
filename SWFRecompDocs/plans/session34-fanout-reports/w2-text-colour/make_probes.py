#!/usr/bin/env python3
"""Probes of w2-text-colour: which colour a text gets.   make_probes.py <repo root> <output dir>
Writes text_cx_{a1_v8,a2_v13}_{low,high} (one stage each) and text_cx_child_{a1_v8,a2_v13}_high (a movie that loads child.swf).

A cell is 52 x 24 px and holds the letters "IV" "VI": a block 8 x 18 px on whole px, and a wedge. The lower half of a
row lies on a blue band, so that alpha shows. Columns are colour transforms, CX below. Rows (text_cx):
  0  DefineText, one colour, on the root                    1  two colours, one per record
  2  DefineText2, two colours with alpha B0 and 60          3  three records: colour A, no colour (keeps A), colour B
  4  two colours in a sprite: the transform on the sprite   5  the same, and the text in it has a transform of its own (CX[2])
  6  "advanced" text (DefineFont3), a dark and a light colour
  7  a button: the transform is in its up state's record    8  placed plain, given the transform by a move in frame 2
  9  the transform, under a clipDepth mask                  10 as 4, the sprite with cacheAsBitmap
  11 the transform and blend mode LAYER on the text         12 the transform and a glow filter on the text
  13 a field with border and ground, placed with it         14 the same field, plain, in a sprite with the transform
  15 as 14, but the transform is set by script (AVM1 Color.setTransform, AVM2 transform.colorTransform)
  16 row 1 plain in a sprite, transform set by script       17 a field; script sets _alpha = 55, 20, 100, 0, 75, 40, 90
  18 as 17, with _alpha on the sprite around it             19 as 15, set on the field itself, not on a clip around it
  20 a device-font field without text (box only), placed with the transform
text_cx_child: rows 0 1 2 4 13 14 of the same, in child.swf; the clip it is loaded into is plain, then (second block) has CX[2].
"""
import struct
import sys
from pathlib import Path

ROOT, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / 'ruffle-tests/tests/swfs/regression/_lib'))
import abcasm  # noqa: E402
import avm1asm as a1  # noqa: E402
import child_shapes as cs  # noqa: E402

tag, path = cs.tag, a1.get_path
A, B = (200, 30, 60), (20, 140, 90)
# (multiply r g b a, of 256), (add r g b a)
CX = [None, ((256, 256, 256, 141), (0, 0, 0, 0)), ((128, 128, 128, 256), (100, 20, 0, 0)), ((256, 256, 256, 256), (90, 90, 90, 0)),
      ((0, 256, 256, 256), (0, 0, 0, 0)), ((256, 256, 256, 256), (0, 0, 0, -100)), ((192, 320, 64, 128), (-40, 30, 60, 40))]
ALPHA = [55, 20, 100, 0, 75, 40, 90]
CW, CH = 52, 24
W = 4 + CW * len(CX)


def cx(c):
    v = c[0] + c[1]
    n = cs.nb(*v)
    b = a1.Bits().u(1, 1).u(1, 1).u(n, 4)
    for x in v:
        b.s(x, n)
    return b.bytes()


def put(depth, cid, x=0, y=0, c=None, name=None, blend=0, filt=None, cache=False, clip=0, move=False):
    d = bytes([(1 if move else 2) | 4 | (8 if c else 0) | (32 if name else 0) | (64 if clip else 0),
               (1 if filt else 0) | (2 if blend else 0) | (4 if cache else 0)])
    d += struct.pack('<H', depth) + (b'' if move else struct.pack('<H', cid)) + cs.matrix(1, 0, 0, 1, x * 20, y * 20)
    d += cx(c) if c else b''
    d += name.encode() + b'\0' if name else b''
    d += struct.pack('<H', clip) if clip else b''
    d += b'\x01' + filt if filt else b''
    d += bytes([blend]) if blend else b''
    d += b'\x01' if cache else b''
    return tag(70, d) if d[1] else tag(26, d[:1] + d[2:])


def sprite(cid, body):
    return tag(39, struct.pack('<HH', cid, 1) + body + tag(1, b'') + tag(0, b''))


def box(cid, rgb, w, h):
    p = [(0, 0), (w * 20, 0), (w * 20, h * 20), (0, h * 20), (0, 0)]
    return cs.shape(cid, [(1, 0, p)], [cs.solid(*rgb)])


GLYPHS = {'I': [(80, -720), (400, -720), (400, 0), (80, 0), (80, -720)], 'V': [(80, -720), (400, -720), (240, 0), (80, -720)]}


def font(fid, k):
    """k = 1: DefineFont2, 20: DefineFont3"""
    sh = [cs.records([(1, 0, [(x * k, y * k) for x, y in GLYPHS[g]])], 1, 0) for g in 'IV']
    d = struct.pack('<H', fid) + bytes([0x84, 1, 2]) + b'Sq' + struct.pack('<H', 2)
    at = 6
    for s in sh:
        d += struct.pack('<H', at)
        at += len(s)
    d += struct.pack('<H', at) + b''.join(sh) + struct.pack('<2H', ord('I'), ord('V'))
    d += struct.pack('<3h', 800 * k, 200 * k, 0) + struct.pack('<2h', 480 * k, 480 * k)
    d += b''.join(cs.rect(80 * k, 400 * k, -720 * k, 0) for _ in 'IV') + struct.pack('<H', 0)
    return tag(48 if k == 1 else 75, d)


def text(cid, recs, alpha=False, fid=1):
    """recs: (letters, colour or None)"""
    d = struct.pack('<H', cid) + cs.rect(0, 1000, -400, 40) + cs.matrix(1, 0, 0, 1, 0, 0) + bytes([1, 10])
    for i, (s, col) in enumerate(recs):
        d += bytes([0x80 | (8 if i == 0 else 0) | (4 if col else 0)]) + (struct.pack('<H', fid) if i == 0 else b'')
        d += bytes(col) if col else b''
        d += struct.pack('<H', 512) if i == 0 else b''
        b = a1.Bits()
        for ch in s:
            b.u('IV'.index(ch), 1).s(240, 10)
        d += bytes([len(s)]) + b.bytes()
    return tag(33 if alpha else 11, d + b'\0')


def field(cid, full=True):
    d = struct.pack('<H', cid) + cs.rect(0, 960, 0, 420)
    d += bytes([0x08 | 0x04 | 0x01 | (0x80 if full else 0), 0x20 | 0x10 | 0x08 | (1 if full else 0)]) + struct.pack('<HH', 1, 512) + bytes(A) + b'\xff'
    d += b'\0' + struct.pack('<HHHh', 0, 0, 0, 0) + b'\0' + (b'IVV\0' if full else b'')
    return tag(37, d)


def button(cid, c):
    r = b'\x01' + struct.pack('<HH', 3, 1) + cs.matrix(1, 0, 0, 1, 0, 0) + cx(c or ((256,) * 4, (0,) * 4))
    r += b'\x08' + struct.pack('<HH', 21, 2) + cs.matrix(1, 0, 0, 1, 0, 0) + cx(((256,) * 4, (0,) * 4)) + b'\0'
    return tag(34, struct.pack('<HBH', cid, 0, 0) + r)


GLOW = b'\x02' + bytes((0, 90, 255, 255)) + struct.pack('<iih', 4 << 16, 4 << 16, 256) + b'\x21'


def defs():
    t = box(20, (60, 120, 200), W, 12) + box(21, (0, 0, 0), 30, 24) + font(1, 1) + font(2, 20)
    t += text(2, [('IVVI', A)]) + text(3, [('IV', A), ('VI', B)]) + text(4, [('IV', A + (0xB0,)), ('VI', B + (0x60,))], True)
    t += text(5, [('I', A), ('V', None), ('VI', B)]) + text(6, [('IV', (70, 10, 20)), ('VI', (240, 240, 120))], fid=2)
    t += tag(74, struct.pack('<HBffB', 6, 1 << 6, 0.0, 0.0, 0))
    return t + field(7) + field(11, False) + sprite(8, put(1, 3)) + sprite(9, put(1, 3, c=CX[2])) + sprite(10, put(1, 7, 0, -18, name='f'))


class Sheet:
    def __init__(self):
        self.t, self.t2, self.d, self.script = b'', b'', 0, []

    def add(self, *a, **k):
        self.d += 1
        self.t += put(self.d, *a, **k)
        return self.d

    def row(self, r, kind):
        self.add(20, 0, CH * r + 13)
        for i, c in enumerate(CX):
            x, y, n = 4 + CW * i, CH * r + 21, 'n%d_%d' % (kind, i)
            if kind <= 3:
                self.add(2 + kind, x, y, c)
            elif kind in (4, 5):
                self.add(4 + kind, x, y, c)
            elif kind == 6:
                self.add(6, x, y, c)
            elif kind == 7:
                self.t = button(40 + i, c) + self.t
                self.add(40 + i, x, y)
            elif kind == 8:
                d = self.add(3, x, y)
                if c:
                    self.t2 += put(d, 0, x, y, c, move=True)
            elif kind == 9:
                self.add(21, x + 6, y - 14, clip=self.d + 2)
                self.add(3, x, y, c)
            elif kind == 10:
                self.add(8, x, y, c, cache=True)
            elif kind == 11:
                self.add(3, x, y, c, blend=2)
            elif kind == 12:
                self.add(3, x, y, c, filt=GLOW)
            elif kind == 13:
                self.add(7, x, y - 18, c)
            elif kind == 20:
                self.add(11, x, y - 18, c)
            elif kind == 14:
                self.add(10, x, y, c)
            else:
                self.add({15: 10, 16: 8, 17: 7, 18: 10, 19: 7}[kind], x, y - (18 if kind in (17, 19) else 0), name=n)
                self.script.append((n, ALPHA[i] if kind in (17, 18) else c))


def script1(todo):
    o = b''
    for n, v in todo:
        if isinstance(v, int):
            o += a1.set_member(path('_root', n), '_alpha', v)
        elif v:
            k = [s for p in zip('rgba', v[0], v[1]) for s in ((p[0] + 'a', p[1] / 2.56), (p[0] + 'b', p[2]))]
            o += b''.join(a1.push(a, float(b)) for a, b in k) + a1.push(len(k)) + b'\x43' + a1.store_register(1) + a1.POP
            o += path('_root', n) + a1.push(1, 'Color') + b'\x40' + a1.store_register(2) + a1.POP
            o += a1.call_method(a1.push_register(2), 'setTransform', a1.push_register(1))
    return o


def script2(c, todo):
    for n, v in todo:
        if v is None:
            continue
        c.get(0).push(n).op('callproperty', 'getChildByName', 1).op('coerce_a').set(5)
        if isinstance(v, int):
            c.get(5).push(v / 100).op('setproperty', 'alpha')
        else:
            c.get(5).op('getproperty', 'transform').op('findpropstrict', 'flash.geom.ColorTransform')
            for m in v[0]:
                c.push(m / 256)
            for a in v[1]:
                c.push(a)
            c.op('constructprop', 'flash.geom.ColorTransform', 8).op('setproperty', 'colorTransform')


def swf(p, version, vm, w, h, frames, low, code1, code2, attrs=True, mark='drawn'):
    """frames: tags of each; the scripts run in the last, which stops."""
    t = tag(69, struct.pack('<I', 8 if vm == 2 else 0)) + tag(9, b'\xff' * 3) + frames[0]
    if vm == 1:
        last = (a1.set_member(path('_root'), '_quality', 'LOW' if low else 'HIGH') if low is not None else b'') + code1 + a1.trace_str(mark) + a1.STOP
        for f in frames[1:]:
            t += tag(1, b'') + f
        t += a1.do_action(last)
    else:
        m = abcasm.Movie(version=version, base='flash.display.MovieClip', name=mark.title(), sealed=False)
        g = m.method('fin')
        if low is not None:
            g.get(0).op('getproperty', 'stage').push('low' if low else 'high').op('setproperty', 'quality')
        code2(g)
        g.trace(mark)
        g.get(0).op('callpropvoid', 'stop', 0).op('returnvoid')
        m.iinit.get(0).push(len(frames) - 1).get(0).op('getproperty', 'fin').op('callpropvoid', 'addFrameScript', 2)
        t += tag(82, struct.pack('<I', 1) + b'\0' + m.abc()) + tag(76, struct.pack('<HH', 1, 0) + mark.title().encode() + b'\0')
        for f in frames[1:]:
            t += tag(1, b'') + f
    b = a1.stage_rect(w, h) + struct.pack('<HH', 24 << 8, len(frames)) + t + tag(1, b'') + tag(0, b'')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b'FWS' + bytes([version]) + struct.pack('<I', len(b) + 8) + b)


def toml(d, q, out, ticks):
    (d / 'test.toml').write_text(f'num_ticks = {ticks}\n\n[image_comparisons.output]\ntolerance = 0\n\n[player_options]\n'
                                 f'with_renderer = {{ optional = false, quality = "{q}" }}\n')
    (d / 'output.txt').write_text(out)


def main():
    for vm, v in ((1, 8), (2, 13)):
        s = Sheet()
        for r in range(21):
            s.row(r, r)
        for q in ('low', 'high'):
            d = OUT / f'text_cx_a{vm}_v{v}_{q}'
            swf(d / 'test.swf', v, vm, W, CH * 21 + 4, [defs() + s.t, s.t2], q == 'low', script1(s.script), lambda g: script2(g, s.script))
            toml(d, q, 'drawn\n', 3)
        s = Sheet()
        for r, k in enumerate((0, 1, 2, 4, 13, 14)):
            s.row(r, k)
        d, h = OUT / f'text_cx_child_a{vm}_v{v}_high', 6 * CH
        swf(d / 'child.swf', v, vm, W, h, [defs() + s.t], None, b'', lambda g: None, mark='child')
        # a font and a text of its own, so that no table row of the child has the parent's number
        own = font(1, 1) + text(3, [('VVVVV', B), ('IIIII', (1, 2, 3))]) + put(1, 3, 4, 2 * h + 21)
        own += sprite(30, b'') + put(2, 30, 0, 0, name='p') + put(3, 30, 0, h, CX[2], name='q')
        code1 = b''.join(a1.call_method(path('_root', n), 'loadMovie', 'child.swf') for n in 'pq')

        def code2(g):
            for n in 'pq':
                g.op('findpropstrict', 'flash.display.Loader').op('constructprop', 'flash.display.Loader', 0).op('coerce_a').set(6)
                g.get(6).op('findpropstrict', 'flash.net.URLRequest').push('child.swf').op('constructprop', 'flash.net.URLRequest', 1).op('callpropvoid', 'load', 1)
                g.get(0).push(n).op('callproperty', 'getChildByName', 1).op('coerce_a').get(6).op('callpropvoid', 'addChild', 1)
        swf(d / 'test.swf', v, vm, W, 2 * h + CH, [own], False, code1, code2)
        toml(d, 'high', 'drawn\nchild\nchild\n', 6)


if __name__ == '__main__':
    main()
