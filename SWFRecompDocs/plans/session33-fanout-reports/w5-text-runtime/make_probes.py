#!/usr/bin/env python3
"""Probes of w5-text-runtime: "advanced" text of several sizes, and text as a mask, each as an AVM1 and an AVM2 movie.
  make_probes.py <repo root> <output dir>
Both movies of a pair put the same objects in the same places. Fonts: Liberation Sans "ls" and Serif "lt", the
DefineFont3 of regression/avm2_text_high (no alignment zones). Black on white unless named. HIGH.

adv_sizes (1000 x 1000; the list is adv_fields()):
  A  one row per size 8 .. 48; columns: Sans pixel, none, subpixel; Serif pixel, none; Sans normal
  B  "l-" with gridFitType none at sizes 8, 12, 16, 24, 40, moved by 0, .1 .. .9 px in x and y: the ramp itself
  C  thickness and sharpness, 12 and 24 px, gridFitType none; then both together, 24 px
  D  14 and 24 px: turned 20 degrees, scaled .7, scaled 1.3 x 1, alpha .5, red, at (.3, .6), (.5, .5), (.7, .9)
  E  antiAliasType set in frame 2: normal -> advanced, advanced -> normal; AVM1 only: placed fields with CSMTextSettings
     (left alone; -> normal; thickness 100 -> 0) and one without (-> advanced)
adv_hints (AVM2 only, 1000 x 1000; hints()): the table hint of DefineFontAlignZones. The Sans font four times: without that tag,
  then with it and hint 0 (thin), 1 (medium), 2 (thick), all zone masks empty so that nothing is moved to a zone.
  One row per size 8 .. 48, gridFitType none, columns no tag, 0, 1, 2; then 14 px "pixel" for the four; then
  "Hg" without the tag at 56 .. 144 px, for the size from which "advanced" text is drawn like any other.
text_mask (640 x 480; masks()): a red box masked by text: 14, 24, 48 px; plain, at (.3, .6), turned 20 degrees, scaled .7,
  "advanced"; the text a field in a clip, and static text in a clip (last two columns)."""
import struct
import sys
import zlib
from pathlib import Path

ROOT, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
REG = ROOT / 'ruffle-tests/tests/swfs/regression'
sys.path.insert(0, str(REG / '_lib'))
import abcasm  # noqa: E402
import avm1asm as a1  # noqa: E402
from avm1asm import tag, push, call_method as call, get_var as var, get_path as path, set_var, set_member  # noqa: E402

SIZES = [8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 22, 24, 28, 32, 36, 40, 48]


def adv_fields():
    """dicts: text font size x y aa fit, and thick sharp rot sx sy col alpha late (antiAliasType set in frame 2)"""
    y = 8
    for z in SIZES:
        for x, font, aa, fit in ((10, 'ls', 'advanced', 'pixel'), (180, 'ls', 'advanced', 'none'), (350, 'ls', 'advanced', 'subpixel'),
                                 (520, 'lt', 'advanced', 'pixel'), (690, 'lt', 'advanced', 'none'), (850, 'ls', 'normal', 'pixel')):
            yield dict(text='Hagfox' if x < 850 else 'Hago', font=font, size=z, x=x, y=y, aa=aa, fit=fit)
        y += int(z * 1.3) + 5
    for z in (8, 12, 16, 24, 40):
        for i in range(10):
            yield dict(text='l-', font='ls', size=z, x=10 + i * 95 + i / 10, y=y + i / 10, aa='advanced', fit='none')
        y += int(z * 1.3) + 5
    combos = [(t, 0) for t in (-200, -100, -50, 50, 100, 200)] + [(0, s) for s in (-400, -200, -100, 100, 200, 400)]
    for z, cs in ((12, combos), (24, combos), (24, [(100, 200), (-100, -200), (100, -200), (-100, 200), (200, 400), (-200, -400)])):
        for i, (t, s) in enumerate(cs):
            yield dict(text='Hago', font='ls', size=z, x=10 + i * 82, y=y, aa='advanced', fit='none', thick=t, sharp=s)
        y += int(z * 1.3) + 5
    for z in (14, 24):
        k = [dict(rot=20), dict(sx=.7, sy=.7), dict(sx=1.3), dict(alpha=.5), dict(col=0xC00000), dict(dx=.3, dy=.6), dict(dx=.5, dy=.5), dict(dx=.7, dy=.9)]
        for i, v in enumerate(k):
            yield dict(dict(text='Hagfox', font='ls', size=z, x=20 + i * 115 + v.pop('dx', 0), y=y + v.pop('dy', 0), aa='advanced', fit='pixel'), **v)
        y += int(z * 1.3) + 20
    for i, (aa, late) in enumerate((('normal', 'advanced'), ('advanced', 'normal'))):
        yield dict(text='Hagfox', font='ls', size=14, x=10 + i * 100, y=y, aa=aa, fit='pixel', late=late)


def hints():
    y = 8
    for z in SIZES:
        for i, font in enumerate(('ls', 'l0', 'l1', 'l2')):
            yield dict(text='Hagfox l-', font=font, size=z, x=10 + i * 245, y=y, aa='advanced', fit='none', w=240)
        y += int(z * 1.3) + 5
    for i, font in enumerate(('ls', 'l0', 'l1', 'l2')):
        yield dict(text='Hagfox', font=font, size=14, x=10 + i * 100 + .3, y=y + .6, aa='advanced', fit='pixel')
    y, x = y + 30, 10
    for z in (56, 72, 88, 100, 110, 120, 124, 126, 127, 128, 130, 144):
        w = int(z * .75) + 6
        if x + w > 990:
            x, y = 10, y + 150
        yield dict(text='H', font='ls', size=z, x=x, y=y, aa='advanced', fit='none')
        x += w


def masks():
    """x y size, kind of the matrix (a b c d tx ty), antiAliasType; None = static text"""
    at = 0
    for r, z in enumerate((14, 24, 48)):
        for c, (m, aa) in enumerate((((1, 0, 0, 1, 0, 0), 'normal'), ((1, 0, 0, 1, .3, .6), 'normal'), ((20,), 'normal'), ((.7, 0, 0, .7, 0, 0), 'normal'),
                                     ((1, 0, 0, 1, 0, 0), 'advanced'), ((1, 0, 0, 1, 0, 0), None), ((1, 0, 0, 1, .3, .6), None))):
            yield 10 + c * 90, 10 + r * 150, z, m, aa
            at += 1


# ---- definitions both movies share
def fonts():
    b = (REG / 'avm2_text_high/test.swf').read_bytes()
    d = b[8:] if b[:1] == b'F' else zlib.decompress(b[8:])
    p = (5 + 4 * (d[0] >> 3) + 7) // 8 + 4
    while p < len(d):
        h, = struct.unpack_from('<H', d, p)
        p += 2
        c, n = h >> 6, h & 63
        if n == 63:
            n, = struct.unpack_from('<I', d, p)
            p += 4
        if c == 75:
            yield d[p:p + n]
        p += n


def nb(*v):
    return max(abs(x).bit_length() + 1 for x in v)


def rect(x0, x1, y0, y1):
    n = nb(x0, x1, y0, y1)
    return a1.Bits().u(n, 5).s(x0, n).s(x1, n).s(y0, n).s(y1, n).bytes()


def static_text(cid, fid, font, text, px):
    q = 5 + font[4]
    ng, = struct.unpack_from('<H', font, q)
    q += 2
    wide = font[2] & 8
    off, = struct.unpack_from('<I' if wide else '<H', font, q + ng * (4 if wide else 2))
    codes = struct.unpack_from('<%dH' % ng, font, q + off)
    adv = struct.unpack_from('<%dH' % ng, font, q + off + 2 * ng + 6)
    gi = [codes.index(ord(c)) for c in text]
    ad = [adv[g] * px // 1024 for g in gi]
    gb, ab = max(gi).bit_length(), nb(*ad)
    d = struct.pack('<H', cid) + rect(0, sum(ad) + 40, 0, px * 30) + b'\0' + bytes([gb, ab])
    d += bytes([0x8F]) + struct.pack('<H', fid) + b'\0\0\0' + struct.pack('<hhH', 40, px * 20 + 20, px * 20)
    b = a1.Bits()
    for g, a in zip(gi, ad):
        b.u(g, gb).s(a, ab)
    return tag(11, d + bytes([len(gi)]) + b.bytes() + b'\0')


def place(depth, cid, tx=0, ty=0, nm=None):
    return tag(26, bytes([6 | (32 if nm else 0)]) + struct.pack('<HH', depth, cid) + a1.matrix_translate(tx, ty) + (nm.encode() + b'\0' if nm else b''))


FONTS = [f for f in fonts()]
NAMES = {'ls': 1, 'lt': 2}
DEFS = b''.join(tag(75, struct.pack('<H', i + 1) + f[2:]) for i, f in enumerate(FONTS))
TEXT = 'gOx'


def f(v):
    return float(v) if v != int(v) else int(v)


def wrap(version, w, h, body, frames, attrs):
    b = a1.stage_rect(w, h) + struct.pack('<HH', 30 << 8, frames) + tag(69, struct.pack('<I', attrs)) + tag(9, b'\xff\xff\xff') + body + a1.end_tag()
    return b'FWS' + bytes([version]) + struct.pack('<I', len(b) + 8) + b


def save(name, data):
    (OUT / name).mkdir(exist_ok=True, parents=True)
    (OUT / name / 'test.swf').write_bytes(data)
    (OUT / name / 'test.toml').write_text('num_ticks = 3\n\n[image_comparisons.output]\ntolerance = 0\n\n[player_options]\nwith_renderer = { optional = false, quality = "high" }\n')
    (OUT / name / 'output.txt').write_text('ok\n')


# ---- AVM1
def new(cls, *args):
    c = b''.join(push(v) for v in reversed(args)) + push(len(args))
    if '.' not in cls:
        return c + push(cls) + b'\x40'
    p = cls.split('.')
    return c + path(*p[:-1]) + push(p[-1]) + b'\x53'


def field1(host, hpath, name, depth, o):
    fp = path(*hpath, name)
    s = call(host, 'createTextField', name, depth, 0, 0, o.get('w', 200), int(o['size'] * 1.4) + 6)
    s += set_var('fmt', new('TextFormat', o['font'], o['size'], o.get('col', 0)))
    for k, v in (('embedFonts', True), ('antiAliasType', o['aa']), ('gridFitType', o.get('fit', 'pixel')), ('selectable', False),
                 ('thickness', o.get('thick')), ('sharpness', o.get('sharp'))):
        if v is not None:
            s += set_member(fp, k, v)
    s += call(fp, 'setNewTextFormat', var('fmt')) + set_member(fp, 'text', o['text'])
    s += set_member(fp, '_x', f(o['x'])) + set_member(fp, '_y', f(o['y']))
    for k, m, q in (('rot', '_rotation', 1), ('sx', '_xscale', 100), ('sy', '_yscale', 100), ('alpha', '_alpha', 100)):
        if k in o:
            s += set_member(fp, m, f(round(o[k] * q, 6)))
    return s


def edit_text(cid, px, text, nm):
    # has text, read only, no select, color, font, outlines
    d = struct.pack('<H', cid) + rect(0, 1600, 0, 500) + bytes([0x80 | 0x08 | 0x04 | 0x01, 0x10 | 0x01]) + struct.pack('<HH', 1, px * 20) + b'\0\0\0\xff'
    return tag(37, d + b'\0' + text.encode() + b'\0')


def csm(cid, thick):
    return tag(74, struct.pack('<HBffB', cid, 1 << 6 | 1 << 3, thick, 0.0, 0))


def adv1():
    s, late, y = b'', b'', 0
    for i, o in enumerate(adv_fields()):
        s += field1(path('_root'), ('_root',), 'f%d' % i, 100 + i, o)
        if 'late' in o:
            late += set_member(path('_root', 'f%d' % i), 'antiAliasType', o['late'])
            y = o['y']
    defs, head = b'', b''
    for i, (thick, what) in enumerate(((0, None), (0, ('antiAliasType', 'normal')), (100, ('thickness', 0)), (None, ('antiAliasType', 'advanced')), (100, None))):
        nm = 'p%d' % i
        defs += edit_text(20 + i, 14, 'Hagfox', nm) + (b'' if thick is None else csm(20 + i, thick))
        head += place(1 + i, 20 + i, (240 + i * 100) * 20, y * 20, nm)
        if what:
            late += set_member(path('_root', nm), *what)
    fr = head + tag(12, set_member(path('_root'), '_quality', 'HIGH') + s + b'\0') + a1.show_frame()
    fr += tag(12, late + a1.trace_str('ok') + a1.STOP + b'\0') + a1.show_frame()
    save('avm1_adv_sizes', wrap(8, 1000, 1000, DEFS + defs + fr, 2, 0))


def mask_sprites():
    d = b''
    for i, z in enumerate((14, 24, 48)):
        d += static_text(30 + i, 1, FONTS[0], TEXT, z) + a1.define_sprite(40 + i, [place(1, 30 + i)])
    return d


STATIC = {14: 40, 24: 41, 48: 42}


def mask1():
    s, head, root = set_member(path('_root'), '_quality', 'HIGH'), b'', path('_root')
    for i, (x, y, z, m, aa) in enumerate(masks()):
        h, k = 'h%d' % i, 'm%d' % i
        s += call(root, 'createEmptyMovieClip', h, 200 + i)
        hp = path('_root', h)
        s += call(hp, 'beginFill', 0xFF0000)
        for j, (a, b) in enumerate(((x - 6, y - 6), (x + 86, y - 6), (x + 86, y + 100), (x - 6, y + 100), (x - 6, y - 6))):
            s += call(hp, 'lineTo' if j else 'moveTo', a, b)
        s += call(hp, 'endFill')
        if aa is None:
            head += place(1 + i, STATIC[z], 0, 0, k)
        else:
            s += call(root, 'createEmptyMovieClip', k, 100 + i)
            s += field1(path('_root', k), ('_root', k), 't', 1, dict(text=TEXT, font='ls', size=z, x=0, y=0, aa=aa, fit='pixel', w=120))
        kp = path('_root', k)
        s += set_member(kp, '_x', f(x + (m[4] if len(m) > 1 else 16))) + set_member(kp, '_y', f(y + (m[5] if len(m) > 1 else 0)))
        if len(m) == 1:
            s += set_member(kp, '_rotation', m[0])
        elif m[0] != 1:
            s += set_member(kp, '_xscale', 70) + set_member(kp, '_yscale', 70)
        s += call(hp, 'setMask', kp)
    save('avm1_text_mask', wrap(8, 640, 480, DEFS + mask_sprites() + head + tag(12, s + a1.trace_str('ok') + a1.STOP + b'\0') + a1.show_frame(), 1, 0))


# ---- AVM2
def make(c, cls, *args):
    c.op('findpropstrict', cls)
    for v in args:
        c.push(v)
    c.op('constructprop', cls, len(args)).op('coerce_a')


def field2(c, reg, o):
    make(c, 'flash.text.TextField')
    c.set(reg)
    make(c, 'flash.text.TextFormat', o['font'], o['size'], o.get('col', 0))
    c.set(3)
    for k, v in (('embedFonts', True), ('antiAliasType', o['aa']), ('gridFitType', o.get('fit', 'pixel')), ('selectable', False), ('thickness', o.get('thick')),
                 ('sharpness', o.get('sharp')), ('width', o.get('w', 200)), ('height', int(o['size'] * 1.4) + 6)):
        if v is not None:
            c.get(reg).push(v).op('setproperty', k)
    c.get(reg).get(3).op('setproperty', 'defaultTextFormat')
    c.get(reg).push(o['text']).op('setproperty', 'text')
    for k, p in (('x', 'x'), ('y', 'y'), ('rot', 'rotation'), ('sx', 'scaleX'), ('sy', 'scaleY'), ('alpha', 'alpha')):
        if k in o:
            c.get(reg).push(f(o[k])).op('setproperty', p)


def movie2(name, w, h, body, defs, head):
    m = abcasm.Movie(version=15, base='flash.display.MovieClip')
    m.iinit.get(0).op('getproperty', 'stage').push('high').op('setproperty', 'quality')
    body(m, m.iinit)
    m.iinit.trace('ok')
    b = DEFS + defs + head + tag(82, struct.pack('<I', 1) + b'\0' + m.abc()) + tag(76, struct.pack('<HH', 1, 0) + b'Test\0') + a1.show_frame()
    save(name, wrap(15, w, h, b, 1, 8))


def adv2(m, c, fields=adv_fields):
    # AVM2 has one frame here, so "late" is set after the field is on the stage.
    for o in fields():
        field2(c, 2, o)
        c.get(0).get(2).op('callpropvoid', 'addChild', 1)
        if 'late' in o:
            c.get(2).push(o['late']).op('setproperty', 'antiAliasType')


def mask2(m, c):
    for n, (x, y, z, k, aa) in enumerate(masks()):
        make(c, 'flash.display.Sprite')
        c.set(4).get(4).op('getproperty', 'graphics').push(0xFF0000).op('callpropvoid', 'beginFill', 1)
        c.get(4).op('getproperty', 'graphics').push(x - 6).push(y - 6).push(92).push(106).op('callpropvoid', 'drawRect', 4)
        c.get(0).get(4).op('callpropvoid', 'addChild', 1)
        if aa is None:
            # the placed clips are children 0 .. 5; adding others leaves them there
            c.get(0).push(sum(1 for q in list(masks())[:n] if q[4] is None)).op('callproperty', 'getChildAt', 1).op('coerce_a').set(5)
        else:
            make(c, 'flash.display.Sprite')
            c.set(5)
            field2(c, 2, dict(text=TEXT, font='ls', size=z, x=0, y=0, aa=aa, fit='pixel', w=120))
            c.get(5).get(2).op('callpropvoid', 'addChild', 1).get(0).get(5).op('callpropvoid', 'addChild', 1)
        c.get(5).push(f(x + (k[4] if len(k) > 1 else 16))).op('setproperty', 'x').get(5).push(f(y + (k[5] if len(k) > 1 else 0))).op('setproperty', 'y')
        if len(k) == 1:
            c.get(5).push(k[0]).op('setproperty', 'rotation')
        elif k[0] != 1:
            c.get(5).push(.7).op('setproperty', 'scaleX').get(5).push(.7).op('setproperty', 'scaleY')
        c.get(4).get(5).op('setproperty', 'mask')


adv1()
mask1()
movie2('avm2_adv_sizes', 1000, 1000, adv2, b'', b'')
hint = b''
for i in range(3):
    ng, = struct.unpack_from('<H', FONTS[0], 5 + FONTS[0][4])
    assert FONTS[0][5:8] == b'ls\0'
    hint += tag(75, struct.pack('<H', 11 + i) + FONTS[0][2:5] + b'l%d\0' % i + FONTS[0][8:])
    hint += tag(73, struct.pack('<HB', 11 + i, i << 6) + (b'\2' + bytes(8) + b'\0') * ng)
movie2('avm2_adv_hints', 1000, 1000, lambda m, c: adv2(m, c, hints), hint, b'')
stat = [q for q in masks() if q[4] is None]
movie2('avm2_text_mask', 640, 480, mask2, mask_sprites(), b''.join(place(1 + i, STATIC[q[2]]) for i, q in enumerate(stat)))
