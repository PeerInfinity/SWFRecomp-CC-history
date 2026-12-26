#!/usr/bin/env python3
"""Probes of w1-pixel-small.   python3 make_probes.py <repo root> <output dir>
Writes <name>/test.swf, test.toml, output.txt (the marker "drawn"). a1 = AVM1, a2 = AVM2, vN = version of the movie.

cxalpha_{with,without}_*  300 x 150, HIGH. Shapes on the root whose pen or second fill lies over a fill, placed at alpha 256, 200,
    128, 64. "with" has a sprite at (240, 10) more, whose child has an alpha too. Outside x >= 230 both must be equal.
crop_*   600 x 420. Blue ground with a yellow band; clips one level down in the sprite h. Columns: blend modes MODES.
    Row 1 scrollRect (8, 6, 30, 24); 2 setMask (a triangle); 3 both; 4 and 5 are 1 and 2 with the clip inside a LAYER, whose
    red ground they blend with; row 6: ALPHA and ERASE in such a LAYER, with scrollRect, with setMask, then with neither.
sum_<kind>_<place>_*  240 x 160, HIGH. Translucent and opaque edges in two groups g1, g2, on white and on a green ground.
    A square with a filter (kind) is drawn before them (first), after them (last), between them (mid) or not at all (none).
twips_*  528 x 576, LOW. Objects at .30 to .60 px, twip by twip (7 columns of 24 px). Four blocks of six rows: a square,
    static text, "advanced" static text, an embedded text field. Rows of a block: x moves, y moves, both, at an even whole
    px; the same at an odd one. Left third: placed on the root. Middle: the same in a sprite at (176, 0).
    Right: that sprite's twin drawn with BitmapData.draw and shown at (352, 0).
advfield_*  352 x 432, LOW. The same grid of "advanced" embedded text fields; three blocks of six rows: grid fit none, pixel, subpixel.
later_*  240 x 160, HIGH, version 13. What follows a square with a filter (blur; "glow_" = glow), one question a movie. shapes: two
    groups of translucent edges, on white and on a green ground. text: static text and embedded fields instead, plain and at alpha .5.
    layer: a MULTIPLY square before the groups. still: "shapes", shot in frame 6 of a movie in which nothing changes. move: the same,
    where the lower left disc moves 1 px in frame 5. made: "shapes" placed in frame 5, the square and the ground in frame 1.
"""
import struct
import sys
from pathlib import Path

ROOT, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / 'ruffle-tests/tests/swfs/regression/_lib'))
import abcasm  # noqa: E402
import avm1asm as a1  # noqa: E402
import child_shapes as cs  # noqa: E402

tag, var, path, call = cs.tag, a1.get_var, a1.get_path, a1.call_method
MODES = (1, 2, 3, 6, 8, 10, 13, 14)


def move(x, y):
    return cs.matrix(1, 0, 0, 1, round(x * 20), round(y * 20))


def cx(alpha):
    n = cs.nb(256, alpha)
    b = a1.Bits().u(0, 1).u(1, 1).u(n, 4)
    for v in (256, 256, 256, alpha):
        b.s(v, n)
    return b.bytes()


def put(depth, cid, x=0, y=0, alpha=None, name=None, blend=0, filt=None):
    d = bytes([6 | (8 if alpha is not None else 0) | (32 if name else 0), (1 if filt else 0) | (2 if blend else 0)])
    d += struct.pack('<HH', depth, cid) + move(x, y)
    d += cx(alpha) if alpha is not None else b''
    d += name.encode() + b'\0' if name else b''
    d += b'\x01' + filt if filt else b''
    return tag(70, d + (bytes([blend]) if blend else b''))


def sprite(cid, body):
    return tag(39, struct.pack('<HH', cid, 1) + body + tag(1, b'') + tag(0, b''))


def poly(cid, rgb, *pts):
    p = [tuple(round(20 * v) for v in q) for q in pts]
    return cs.shape(cid, [(1, 0, p + p[:1])], [cs.solid(*rgb)])


def box(cid, rgb, w, h, x=0, y=0):
    return poly(cid, rgb, (x, y), (x + w, y), (x + w, y + h), (x, y + h))


def write(name, version, vm, w, h, tags, quality, script1=b'', script2=None):
    """script2(c, m): code of the document class's constructor."""
    attrs = tag(69, struct.pack('<I', 8 if vm == 2 else 0)) if version >= 8 else b''
    low = quality == 'low'
    if vm == 1:
        code = (a1.push('_root', 19, 'LOW') + b'\x23' if low else b'') + script1 + a1.trace_str('drawn') + a1.STOP
        tags += a1.do_action(code)
    else:
        m = abcasm.Movie(version=version, base='flash.display.MovieClip', name='Test', sealed=False)
        c = m.iinit
        if low:   # stage is null in the wrapper
            c.get(0).op('getproperty', 'stage').push(None).op('ifeq', 'none')
            c.get(0).op('getproperty', 'stage').push('low').op('setproperty', 'quality').at('none')
        if script2:
            script2(c)
        c.trace('drawn')
        tags += tag(82, struct.pack('<I', 1) + b'\0' + m.abc()) + tag(76, struct.pack('<HH', 1, 0) + b'Test\0')
    b = a1.stage_rect(w, h) + struct.pack('<HH', 24 << 8, 1) + attrs + tag(9, b'\xff' * 3) + tags + tag(1, b'') + tag(0, b'')
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    (d / 'test.swf').write_bytes(b'FWS' + bytes([version]) + struct.pack('<I', len(b) + 8) + b)
    (d / 'test.toml').write_text('num_ticks = 1\n\n[image_comparisons.output]\ntolerance = 0\n\n[player_options]\n'
                                 f'with_renderer = {{ optional = false, quality = "{quality}" }}\n')
    (d / 'output.txt').write_text('drawn\n')


# ---------------------------------------------------------------- 1
def cxalpha(name, version, vm, extra):
    P = [(0, 0), (700, 90), (640, 760), (60, 610), (0, 0)]
    Q = [(200, 150), (900, 330), (380, 700), (200, 150)]
    ln = [(200, (0, 90, 60))]
    t = cs.shape(1, [(1, 1, P)], [cs.solid(200, 0, 40)], ln)               # a fill under its own thick pen
    ramp = bytes([0x10]) + cs.matrix(.021, .011, -.011, .021, 400, 420) + bytes([2, 0, 255, 240, 0, 255, 0, 30, 160])
    t += cs.shape(2, [(1, 1, P)], [ramp], ln)                              # a gradient under one
    # two layers of styles in one shape: the second fill lies over the first
    bits = a1.Bits().u(1, 4).u(0, 4)

    def outline(pts):
        n = cs.nb(*pts[0])
        bits.u(0, 1).u(0, 2).u(1, 1).u(0, 1).u(1, 1).u(n, 5).s(pts[0][0], n).s(pts[0][1], n)
        bits.u(1, 1)
    # DefineShape2: StateNewStyles carries fresh tables and bit counts
    d = struct.pack('<H', 3) + cs.bounds([(0, 0, P), (0, 0, Q)]) + b'\x01' + cs.solid(200, 0, 40) + b'\x00'
    def edges(pts):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(2, cs.nb(x1 - x0, y1 - y0))
            bits.u(1, 1).u(1, 1).u(n - 2, 4).u(1, 1).s(x1 - x0, n).s(y1 - y0, n)
    outline(P)
    edges(P)
    n = cs.nb(*Q[0])
    # flags: NewStyles, LineStyle, FillStyle1, FillStyle0, MoveTo; FillStyle1 of the old table = 0 first
    bits.u(0, 1).u(1, 1).u(0, 1).u(1, 1).u(0, 1).u(1, 1).u(n, 5).s(Q[0][0], n).s(Q[0][1], n).u(0, 1)
    d += bits.bytes() + b'\x01' + cs.solid(0, 60, 220) + b'\x00'
    bits = a1.Bits().u(1, 4).u(0, 4).u(0, 1).u(0, 1).u(0, 1).u(1, 1).u(0, 1).u(0, 1).u(1, 1)
    edges(Q)
    d += bits.u(0, 6).bytes()
    t += tag(22, d)
    k = 1
    for c, al in enumerate((None, 200, 128, 64)):
        for r in range(3):
            if r == 2 and c == 3:
                continue
            t += put(k, 1 + r, 6.35 + 56 * c, 6.65 + 48 * r, alpha=al)
            k += 1
    if extra:
        t += sprite(10, put(1, 1, 0, 0, alpha=128)) + put(k, 10, 240, 10, alpha=200)
    write(name, version, vm, 300, 150, t, 'high')


# ---------------------------------------------------------------- 2
def crop(name, version, vm, quality):
    t = box(1, (40, 90, 200), 600, 420) + box(2, (250, 220, 60), 600, 14, 0, 20)
    t += box(4, (210, 60, 30), 50, 44) + poly(5, (60, 200, 120), (10, 4), (46, 20), (18, 40))
    t += sprite(6, put(1, 4) + put(2, 5))                          # the content
    t += poly(7, (0, 0, 0), (4, 3), (47, 12), (20, 41)) + sprite(8, put(1, 7))   # the mask
    t += box(9, (200, 40, 90), 60, 24, -4, -4)
    script, todo = b'', []
    inner, dep, cid = b'', 1, 20
    rows = [('s', 0), ('m', 0), ('sm', 0), ('s', 1), ('m', 1)]
    for r, (what, layer) in enumerate(rows):
        for c, mode in enumerate(MODES):
            x, y, n = 12 + 72 * c, 10 + 68 * r, f'{r}{c}'
            body = lambda x, y: put(2, 6, x, y, name='c' + n, blend=mode) + (put(3, 8, x, y, name='m' + n) if 'm' in what else b'')
            if layer:
                t += sprite(cid, put(1, 9) + body(0, 0))
                inner += put(dep, cid, x, y, name='l' + n, blend=2)
                cid, dep = cid + 1, dep + 1
            else:
                inner += b''.join((put(dep, 6, x, y, name='c' + n, blend=mode),
                                   put(dep + 1, 8, x, y, name='m' + n) if 'm' in what else b''))
                dep += 2
            todo.append((['h'] + (['l' + n] if layer else []), n, what))
    for c, (mode, what) in enumerate((m, w) for w in ('s', 'm', '') for m in (11, 12)):
        n = f'5{c}'
        t += sprite(cid, put(1, 9) + put(2, 6, 0, 0, name='c' + n, blend=mode, alpha=128)
                    + (put(3, 8, 0, 0, name='m' + n) if 'm' in what else b''))
        inner += put(dep, cid, 12 + 72 * c, 350, name='l' + n, blend=2)
        cid, dep = cid + 1, dep + 1
        todo.append((['h', 'l' + n], n, what))
    t += sprite(90, inner) + put(1, 1) + put(2, 2) + put(3, 2, 0, 68) + put(4, 2, 0, 136) + put(5, 90, 0, 0, name='h')
    for p, n, what in todo:
        clip = path('_root', *p, 'c' + n)
        if 'm' in what:
            script += call(clip, 'setMask', path('_root', *p, 'm' + n))
        if 's' in what:
            rect = a1.push(24, 30, 6, 8, 4) + path('flash', 'geom') + a1.push('Rectangle') + b'\x53'
            script += a1.set_member(clip, 'scrollRect', rect)

    def script2(c):
        def find(p):
            c.get(0)
            for q in p:
                c.push(q).op('callproperty', 'getChildByName', 1)
            c.op('coerce_a')
        for p, n, what in todo:
            if 'm' in what:
                find(p + ['c' + n]), find(p + ['m' + n]), c.op('setproperty', 'mask')
            if 's' in what:
                find(p + ['c' + n])
                c.op('findpropstrict', 'flash.geom.Rectangle').push(8).push(6).push(30).push(24)
                c.op('constructprop', 'flash.geom.Rectangle', 4).op('setproperty', 'scrollRect')
    write(name, version, vm, 600, 420, t, quality, script, script2)


# ---------------------------------------------------------------- 3
def fx(v):
    return struct.pack('<i', round(v * 65536))


FILTERS = {
    'blur': b'\x01' + fx(6) + fx(6) + b'\x08',
    'blur0': b'\x01' + fx(0) + fx(0) + b'\x08',
    'glow': b'\x02' + bytes((255, 120, 0, 255)) + fx(6) + fx(6) + struct.pack('<h', 256) + b'\x21',
    'shadow': b'\x00' + bytes((0, 0, 0, 255)) + fx(4) + fx(4) + fx(.785398) + fx(5) + struct.pack('<h', 256) + b'\x21',
    'matrix': b'\x06' + struct.pack('<20f', .8, .1, 0, 0, 10, 0, .9, 0, 0, 0, .1, 0, .7, 0, 0, 0, 0, 0, 1, 0),
}


def scene_sum(name, version, vm, kind, place):
    t = box(1, (90, 180, 120), 120, 160) + cs.shape(2, [(1, 0, cs.disc(0, 0, 400))], [cs.solid(200, 0, 40)])
    t += poly(3, (20, 60, 220), (0, 0), (43, 9), (30, 37), (5, 28)) + box(4, (120, 40, 160), 34, 34)
    t += put(1, 1, 120, 0)
    d = 2

    def group(y, al):
        nonlocal t, d
        for x in (22.35, 142.35):
            t += put(d, 2, x, y + .65, alpha=al) + put(d + 1, 3, x + 3.3, y - 12.55, alpha=al)
            d += 2

    def square():
        nonlocal t, d
        if place != 'none':
            t += put(d, 4, 74.3, 62.7, filt=FILTERS[kind])
        d += 1
    if place == 'first':
        square()
    group(26, 140), group(74, None)
    if place in ('mid', 'none'):
        square()
    group(122, 90)
    t += put(d, 2, 104.2, 104.6, alpha=140)      # an edge over the filtered square, unless that is last
    d += 1
    if place == 'last':
        square()
    write(name, version, vm, 240, 160, t, 'high')


# ---------------------------------------------------------------- 4
def twips(name, version, vm, quality='low'):
    font = cs.font_tag()
    t = tag(75, struct.pack('<H', 50) + font[2:]) + box(1, (0, 0, 0), 9, 9)
    t += cs.text(2, 50, font, 'h', 14) + cs.text(3, 50, font, 'h', 14)
    t += tag(74, struct.pack('<HBffB', 3, 0x40, 0, 0, 0))
    ed = struct.pack('<H', 4) + cs.rect(0, 440, 0, 400) + bytes([0x8D, 0x11]) + struct.pack('<HH', 50, 280) + b'\0\0\0\xff'
    t += tag(37, ed + b'\0h\0')

    def grid(first):
        out, d = b'', first
        for k in range(4):
            for r in range(6):
                for i in range(7):
                    f, odd = .3 + .05 * i, r // 3
                    x = 2 + 24 * i + odd + (f if r % 3 != 1 else 0)
                    y = 2 + 24 * (6 * k + r) + odd + (f if r % 3 != 0 else 0)
                    out += put(d, 1 + k, x, y)
                    d += 1
        return out
    t += sprite(10, grid(1)) + put(1, 10, 0, 3000, name='src') + put(2, 10, 176, 0, name='mid') + grid(10)
    p = lambda *v: b''.join(a1.push(x) for x in reversed(v)) + a1.push(len(v))
    s = a1.set_var('b', p(168, 576, False, 0xffffff) + path('flash', 'display') + a1.push('BitmapData') + b'\x53')
    s += call(var('b'), 'draw', path('_root', 'src')) + call(var('_root'), 'createEmptyMovieClip', 'o', 5000)
    s += call(path('_root', 'o'), 'attachBitmap', var('b'), 1) + a1.set_member(path('_root', 'o'), '_x', 352)

    def script2(c):
        c.op('findpropstrict', 'flash.display.BitmapData').push(168).push(576).push(False).push(0xffffff)
        c.op('constructprop', 'flash.display.BitmapData', 4).op('coerce_a').set(1)
        c.get(1).get(0).push('src').op('callproperty', 'getChildByName', 1).op('callpropvoid', 'draw', 1)
        c.op('findpropstrict', 'flash.display.Bitmap').get(1).op('constructprop', 'flash.display.Bitmap', 1).op('coerce_a').set(2)
        c.get(2).push(352).op('setproperty', 'x').get(0).get(2).op('callpropvoid', 'addChild', 1)
    write(name, version, vm, 528, 576, t, quality, s, script2)


for vm, v in ((1, 8), (1, 13), (2, 13)):
    s = f'a{vm}_v{v}'
    cxalpha('cxalpha_with_' + s, v, vm, True)
    cxalpha('cxalpha_without_' + s, v, vm, False)
    for kind in FILTERS:
        for where in ('first', 'last') + (('mid',) if kind == 'blur' else ()):
            scene_sum(f'sum_{kind}_{where}_{s}', v, vm, kind, where)
    scene_sum(f'sum_none_{s}', v, vm, None, 'none')
for q in ('low', 'high'):
    crop(f'crop_{q}_a1_v13', 13, 1, q)
    crop(f'crop_{q}_a2_v13', 13, 2, q)
for vm, v in ((1, 8), (1, 12), (1, 13), (2, 13)):
    twips(f'twips_a{vm}_v{v}', v, vm)


def advfields(name, version, vm):
    font = cs.font_tag()
    t = tag(75, struct.pack('<H', 50) + font[2:])
    for k in range(3):
        ed = struct.pack('<H', 1 + k) + cs.rect(0, 440, 0, 400) + bytes([0x8D, 0x11]) + struct.pack('<HH', 50, 280) + b'\0\0\0\xff'
        t += tag(37, ed + b'\0h\0') + tag(74, struct.pack('<HBffB', 1 + k, 0x40 | k << 3, 0, 0, 0))

    def grid(first):
        out, d = b'', first
        for k in range(3):
            for r in range(6):
                for i in range(7):
                    f, odd = .3 + .05 * i, r // 3
                    out += put(d, 1 + k, 2 + 24 * i + odd + (f if r % 3 != 1 else 0), 2 + 24 * (6 * k + r) + odd + (f if r % 3 != 0 else 0))
                    d += 1
        return out
    t += sprite(10, grid(1)) + put(1, 10, 0, 3000, name='src') + put(2, 10, 176, 0, name='mid') + grid(10)
    write(name, version, vm, 352, 432, t, 'low')


for vm, v in ((1, 8), (1, 10), (1, 12), (1, 13), (2, 13)):
    advfields(f'advfield_a{vm}_v{v}', v, vm)


def later(name, what, kind='blur'):
    font = cs.font_tag()
    t = box(1, (90, 180, 120), 120, 160) + cs.shape(2, [(1, 0, cs.disc(0, 0, 400))], [cs.solid(200, 0, 40)])
    t += poly(3, (20, 60, 220), (0, 0), (43, 9), (30, 37), (5, 28)) + box(4, (120, 40, 160), 34, 34) + box(5, (200, 220, 90), 30, 30)
    t += tag(75, struct.pack('<H', 50) + font[2:]) + cs.text(6, 50, font, 'h', 28)
    ed = struct.pack('<H', 7) + cs.rect(0, 800, 0, 800) + bytes([0x8D, 0x11]) + struct.pack('<HH', 50, 560) + b'\0\0\0\xff'
    t += tag(37, ed + b'\0h\0') + put(1, 1, 120, 0) + put(2, 4, 74.3, 62.7, filt=FILTERS[kind])
    if what == 'layer':
        t += put(3, 5, 104.6, 10.4, blend=3)
    after, d = b'', 10
    for y, al in ((36, 140), (112, None)):
        for x in (22.35, 142.35):
            if what == 'text':
                after += put(d, 6, x, y - 20, alpha=al) + put(d + 1, 7, x + 34.4, y - 19.6, alpha=al)
            else:
                after += put(d, 2, x, y + .65, alpha=al) + put(d + 1, 3, x + 3.3, y - 12.55, alpha=al)
            d += 2
    frames = [b''] * 6
    frames[4 if what == 'made' else 0] = after
    if what == 'move':
        frames[4] = tag(26, struct.pack('<BH', 5, 14) + move(23.35, 112.65))
    frames = frames if what in ('still', 'move', 'made') else frames[:1]
    frames[-1] += a1.do_action(a1.trace_str('drawn') + a1.STOP)
    b = a1.stage_rect(240, 160) + struct.pack('<HH', 24 << 8, len(frames)) + tag(69, bytes(4)) + tag(9, b'\xff' * 3) + t
    b += b''.join(f + tag(1, b'') for f in frames) + tag(0, b'')
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    (d / 'test.swf').write_bytes(b'FWS' + bytes([13]) + struct.pack('<I', len(b) + 8) + b)
    (d / 'test.toml').write_text(f'num_ticks = {len(frames)}\n\n[image_comparisons.output]\ntolerance = 0\n\n[player_options]\n'
                                 'with_renderer = { optional = false, quality = "high" }\n')
    (d / 'output.txt').write_text('drawn\n')


for what in ('shapes', 'text', 'layer', 'still', 'move', 'made'):
    later('later_' + what, what)
    later('later_glow_' + what, what, 'glow')
