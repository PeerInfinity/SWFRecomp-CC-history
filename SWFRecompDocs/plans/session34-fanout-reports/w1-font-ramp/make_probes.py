#!/usr/bin/env python3
"""Probes of w1-font-ramp: which font NAMES change the levels of "advanced" text.
  make_probes.py <repo root> <output dir>          (needs the mirrors of avm2 and fonts)
One free font (Noto Sans, hint medium, of avm2/edittext_font_size; Source Code Pro Bold, thick, and Source Code Pro, thin, of
fonts/embed_matching/fallback_preferences) cut down to "o", "s" and blank, defined once per name. Copy i has every outline
moved by (3 (i % 10), 3 (i / 10)) of 20480 units (at most .07 px), so that no two copies are alike.
Black on white, 1000 x 1000, gridFitType none, HIGH. A cell is one name: "os" at 8 .. 12 px, "o" at 14 .. 48 px, on one row; 3 cells a
row, 34 px a row. cells.txt beside each movie names them in order.
  names_a, names_b (AVM2 fields)         all names, regular
  avm1_static_names_a, _b                the same as static text, version 8
  avm1_fields                            the first 28 names as fields, version 8
  names_a_rev (AVM2)                     names_a defined and used in the reverse order
  styles_1 .. 3 (AVM2)                   the first 28 names a sheet, as bold, italic, bold italic
  hints_1 .. 3 (AVM2)                    the same names, with hint thin, thick, and without the zones tag
  case (AVM2)                            other cases and blanks (Flash finds fonts without regard to case)
  mix (AVM2)                             some names: colours, fits, thickness and sharpness
  mix_dark (AVM2)                        some names in white, grey and red on black
  colors_white, _black (AVM2)            one name in up to 84 colours, on both papers
  alone_<name> (AVM2)                    one font only"""
import struct
import sys
from pathlib import Path

ROOT, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
W7 = Path(__file__).resolve().parent / 'w7_make_probes.py'
exec(compile(W7.read_text().split('\nPARTS = {')[0], str(W7), 'exec'))   # corpus, zones, f16, noto, notoz, F6, Z6, field1 ..

abcasm.OPS.update(bitand=0xA8)
abcasm.OPS['not'] = 0x96
SZ = [8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 24, 28, 32, 40, 48]
KNOWN = ['Arial', 'Arial Black', 'Arial Narrow', 'Verdana', 'Tahoma', 'Georgia', 'Times New Roman', 'Trebuchet MS', 'Courier New',
         'Comic Sans MS', 'Impact', 'Lucida Console', 'Lucida Sans Unicode', 'Palatino Linotype', 'Microsoft Sans Serif', 'Franklin Gothic Medium',
         'Sylfaen', 'Helvetica', 'Times', 'Courier', 'Geneva', 'Garamond', 'Book Antiqua', 'Bookman Old Style', 'Century Gothic', 'Haettenschweiler',
         'Calibri', 'Zzyzx',
         'Cambria', 'Candara', 'Consolas', 'Constantia', 'Corbel', 'Segoe UI', 'Myriad Pro', 'Minion Pro', 'Myriad', 'Minion', 'Lucida Grande', 'Lucida Sans',
         'Lucida Bright', 'Lucida Handwriting', 'Lucida Sans Typewriter', 'Palatino', 'Century', 'Century Schoolbook', 'Monaco', 'Monotype Corsiva', 'Gill Sans',
         'Gill Sans MT', 'Futura', 'Optima', 'Helvetica Neue', 'Rockwell', 'Zzyzy',
         'Marker Felt', 'Andale Mono', 'Symbol', 'Webdings', 'Wingdings', 'Marlett', 'MS Sans Serif', 'MS Serif', 'MS Gothic', 'MS PGothic', 'MS UI Gothic',
         'MS Mincho', 'MS PMincho', 'SimSun', 'SimHei', 'PMingLiU', 'MingLiU', 'Gulim', 'Batang', 'Dotum', 'Osaka', 'Mangal', 'Latha', 'Shruti', 'Raavi',
         'Tunga', 'Gautami', 'Estrangelo Edessa', 'Zzyzz']
MORE = ['_sans', '_serif', '_typewriter', 'Arial Unicode MS', 'ArialMT', 'Arial Bold', 'Arial Rounded MT Bold', 'Arial CE', 'Impact Regular', 'Impact Bold',
        'ImpactMT', 'Impac', 'Impacts', 'My Impact', 'Impact_0', 'Verdana Bold', 'Verdana Ref', 'Tahoma Bold', 'Georgia Bold', 'Times New Roman Bold',
        'TimesNewRomanPSMT', 'Times New Roman PS', 'Trebuchet', 'CourierNewPSMT', 'Comic Sans', 'Lucida', 'Helvetica CY', 'Zzyzx',
        'Bitstream Vera Sans', 'DejaVu Sans', 'Liberation Sans', 'Noto Sans', 'Source Code Pro', 'Source Sans Pro', 'Open Sans', 'Roboto', 'Ubuntu', 'Droid Sans',
        'Adobe Garamond Pro', 'Garamond Premier Pro', 'Warnock Pro', 'Caslon', 'Adobe Caslon Pro', 'Baskerville', 'Bodoni', 'Bodoni MT', 'Didot', 'Hoefler Text',
        'Cochin', 'Copperplate', 'Copperplate Gothic Bold', 'Papyrus', 'Skia', 'Chicago', 'Charcoal', 'Capitals', 'New York', 'Apple Chancery', 'Gadget',
        'Techno', 'Textile', 'Sand', 'Univers', 'Frutiger', 'Trajan Pro', 'Eurostile', 'Bauhaus 93', 'Bell MT', 'Berlin Sans FB', 'Britannic Bold', 'Broadway',
        'Brush Script MT', 'Californian FB', 'Cooper Black', 'Curlz MT', 'Elephant', 'Engravers MT', 'Eras Medium ITC', 'Footlight MT Light',
        'Goudy Old Style', 'Harrington', 'Jokerman', 'Perpetua', 'Tw Cen MT']
CASE = ['impact', 'IMPACT ', ' Impact', 'Impact  ', 'arial', 'ARIAL ', ' Arial', 'verdana', 'VERDANA ', 'times new roman', 'Times  New Roman', 'TimesNewRoman', 'georgia',
        'tahoma', 'courier new', 'CourierNew', 'trebuchet ms', 'TrebuchetMS', 'comic sans ms', 'ComicSansMS', 'arial black', 'ArialBlack', 'Arial-Black',
        'ArialNarrow', 'arial narrow', 'lucida console', 'palatino linotype', 'Zzyzx']
MIX = ['Zzyzx', 'Impact', 'Arial', 'Verdana', 'Georgia', 'Times New Roman', 'Courier New', 'Tahoma']


def bits(b):
    v, n = int.from_bytes(b, 'big'), len(b) * 8
    at = [0]

    def u(k):
        at[0] += k
        return v >> (n - at[0]) & ((1 << k) - 1) if k else 0

    def s(k):
        r = u(k)
        return r - (1 << k) if k and r >> (k - 1) else r
    return u, s


def contours(b):
    """A glyph's shape as [(kind, numbers)]: m x y (absolute), l dx dy, c dx dy dx dy; fill styles kept as (f0, f1) of the moves."""
    u, s = bits(b)
    nf, nl, out = u(4), u(4), []
    while True:
        if u(1):
            if u(1):
                n = u(4) + 2
                if u(1):
                    out.append(('l', s(n), s(n)))
                elif u(1):
                    out.append(('l', 0, s(n)))
                else:
                    out.append(('l', s(n), 0))
            else:
                n = u(4) + 2
                out.append(('c', s(n), s(n), s(n), s(n)))
        else:
            fl = u(5)
            if fl == 0:
                return out
            assert not fl & 16
            m = None
            if fl & 1:
                n = u(5)
                m = (s(n), s(n))
            f0 = u(nf) if fl & 2 else None
            f1 = u(nf) if fl & 4 else None
            if fl & 8:
                u(nl)
            out.append(('m', m, f0, f1))


def shape(cs, dx, dy):
    b = a1.Bits().u(1, 4).u(0, 4)
    for c in cs:
        if c[0] == 'm':
            _, m, f0, f1 = c
            b.u(0, 1).u(0, 2).u(f1 is not None, 1).u(f0 is not None, 1).u(m is not None, 1)
            if m is not None:
                x, y = m[0] + dx, m[1] + dy
                b.u(nb(x, y), 5).s(x, nb(x, y)).s(y, nb(x, y))
            if f0 is not None:
                b.u(f0, 1)
            if f1 is not None:
                b.u(f1, 1)
        else:
            n = max(nb(*c[1:]), 2)
            b.u(1, 1).u(c[0] == 'l', 1).u(n - 2, 4)
            if c[0] == 'l':
                b.u(1, 1)
            for v in c[1:]:
                b.s(v, n)
    return b.u(0, 6).bytes()


def cut(font, zone, chars=' os'):
    """(ascent.., shapes, advances, zone records) of a DefineFont3 body"""
    q = 5 + font[4]
    ng, = struct.unpack_from('<H', font, q)
    q, wide = q + 2, font[2] & 8
    z = 4 if wide else 2
    off = struct.unpack_from('<%d%s' % (ng + 1, 'I' if wide else 'H'), font, q)
    codes = struct.unpack_from('<%dH' % ng, font, q + off[ng])
    lay = q + off[ng] + 2 * ng
    met = struct.unpack_from('<3h', font, lay)
    adv = struct.unpack_from('<%dh' % ng, font, lay + 6)
    gi = [codes.index(ord(c)) for c in chars]
    return met, [contours(font[q + off[g]:q + off[g + 1]]) for g in gi], [adv[g] for g in gi], [zone[3 + 10 * g:13 + 10 * g] for g in gi], [ord(c) for c in chars], zone[2] >> 6


BASE = {'medium': cut(noto, notoz), 'thin': cut(F6[1], Z6[1]), 'thick': cut(F6[5], Z6[5])}


def font3(fid, name, base, style=0, hint=None, i=0):
    """DefineFont3 + DefineFontAlignZones; hint None = the font's own, -1 = no zones tag; style 1 bold, 2 italic"""
    met, gl, adv, zr, codes, own = BASE[base]
    nm = name.encode() + b'\0'
    sh = [shape(g, 3 * (i % 10), 3 * (i // 10)) if g else b'\x10\0' for g in gl]
    o, at = [], 4 * (len(gl) + 1)
    for g in sh + [b'']:
        o.append(at)
        at += len(g)
    d = struct.pack('<HBBB', fid, 0x80 | 0x08 | 0x04 | (1 if style & 1 else 0) | (2 if style & 2 else 0), 1, len(nm)) + nm + struct.pack('<H', len(gl))
    d += struct.pack('<%dI' % len(o), *o) + b''.join(sh) + struct.pack('<%dH' % len(codes), *codes) + struct.pack('<3h', *met)
    d += struct.pack('<%dh' % len(adv), *adv) + b''.join(rect(0, 0, 0, 0) for _ in gl) + struct.pack('<H', 0)
    t = tag(75, d)
    if hint != -1:
        t += tag(73, struct.pack('<HB', fid, (own if hint is None else hint) << 6) + b''.join(zr))
    return t


def field2s(c, reg, o):
    field2(c, reg, o)
    if o.get('style'):
        for bit, k in ((1, 'bold'), (2, 'italic')):
            if o['style'] & bit:
                c.get(3).push(True).op('setproperty', k)
        c.get(reg).get(3).op('callpropvoid', 'setTextFormat', 1)


def cell(i, font, **kw):
    x, y = 4 + i % 3 * 332, 34 * (i // 3) - 8
    for z in SZ:
        t = 'os' if z <= 12 else 'o'
        # the base lines of a row in one line: ascent of Noto Sans ~ 1.07 em
        yield dict(dict(text=t, font=font, size=z, x=x, y=y + int(round((48 - z) * .9)), aa='advanced', fit='none', w=70), **kw)
        x += int(z * (1.15 if z <= 12 else .62)) + 5


def sheet(name, cells, vm=2, rev=False, paper=0xFFFFFF):
    """cells: (label, font name, base, style, hint, keywords); one font per (name, style)"""
    n = list(enumerate(cells))
    order = n[::-1] if rev else n
    ids = {}
    for i, c in order:
        ids.setdefault((c[1], c[3]), (1 + len(ids), i, c))
    defs = b''.join(font3(f, c[1], c[2], c[3], c[4], i) for f, i, c in ids.values())
    if vm == 0:   # static text
        head = b''
        for i, c in order:
            f, j, d = ids[c[1], c[3]]
            body = font3(f, d[1], d[2], d[3], d[4], j)
            body = body[6:6 + struct.unpack_from('<I', body, 2)[0]]
            for k, o in enumerate(cell(i, c[1])):
                cid = 1000 + 20 * i + k
                defs += static_text(cid, f, body, o['text'], o['size']) + tag(74, struct.pack('<HBffB', cid, 1 << 6, 0.0, 0.0, 0))
                head += place(1 + 20 * i + k, cid, o['x'] * 20, o['y'] * 20)
        save(name, wrap(8, 1000, 1000, defs + head + tag(12, set_member(path('_root'), '_quality', 'HIGH') + a1.trace_str('ok') + a1.STOP + b'\0') + a1.show_frame(), 1, 0))
        (OUT / name / 'cells.txt').write_text(''.join('%d\t%s\n' % (i, c[0]) for i, c in n))
        return
    fields = [f for i, c in order for f in cell(i, c[1], style=c[3], **c[5])]
    if vm == 1:
        s = b''.join(tag(12, field1(path('_root'), ('_root',), 'f%d' % i, 1000 + i, o) + b'\0') for i, o in enumerate(fields))
        save(name, wrap(8, 1000, 1000, defs + tag(12, set_member(path('_root'), '_quality', 'HIGH') + b'\0') + s + tag(12, a1.trace_str('ok') + a1.STOP + b'\0') + a1.show_frame(), 1, 0))
    else:
        globals()['DEFS'] = b''

        def body(m, c):
            keys = ('text', 'font', 'size', 'col', 'aa', 'fit', 'thick', 'sharp', 'x', 'y', 'style')
            g = m.method('put', len(keys))
            r = {k: 1 + i for i, k in enumerate(keys)}
            make(g, 'flash.text.TextField')
            g.set(20)
            g.op('findpropstrict', 'flash.text.TextFormat').get(r['font']).get(r['size']).get(r['col']).op('constructprop', 'flash.text.TextFormat', 3).op('coerce_a').set(21)
            for bit, k in ((1, 'bold'), (2, 'italic')):
                g.get(21).get(r['style']).push(bit).op('bitand').push(0).op('equals').op('not').op('setproperty', k)
            for k, v in (('embedFonts', True), ('selectable', False), ('width', 70), ('height', 80)):
                g.get(20).push(v).op('setproperty', k)
            for k, v in (('antiAliasType', 'aa'), ('gridFitType', 'fit'), ('thickness', 'thick'), ('sharpness', 'sharp'), ('x', 'x'), ('y', 'y')):
                g.get(20).get(r[v]).op('setproperty', k)
            g.get(20).get(21).op('setproperty', 'defaultTextFormat').get(20).get(r['text']).op('setproperty', 'text')
            g.get(0).get(20).op('callpropvoid', 'addChild', 1).op('returnvoid')
            for o in fields:
                o = dict(dict(col=0, thick=0, sharp=0), **o)
                c.get(0)
                for k in keys:
                    c.push(o[k])
                c.op('callpropvoid', 'put', len(keys))
        movie2(name, 1000, 1000, body, defs, b'')
        if paper == 0:
            q = OUT / name / 'test.swf'
            q.write_bytes(q.read_bytes().replace(tag(9, b'\xff\xff\xff'), tag(9, b'\0\0\0'), 1))
    (OUT / name / 'cells.txt').write_text(''.join('%d\t%s\n' % (i, c[0]) for i, c in n))


def plain(names, base='medium', style=0, hint=None, **kw):
    return [('%s|%s|%d|%s|%s' % (n, base, style, hint, kw or ''), n, base, style, hint, kw) for n in names]


if __name__ == '__main__':
    assert len(KNOWN) == 84 == len(MORE), (len(KNOWN), len(MORE))
    for v, vm in (('avm2_', 2), ('avm1_static_', 0)):
        sheet(v + 'names_a', plain(KNOWN), vm)
        sheet(v + 'names_b', plain(MORE), vm)
    sheet('avm1_fields', plain(KNOWN[:28]), 1)
    sheet('avm2_names_a_rev', plain(KNOWN), 2, True)
    for k in range(3):
        n = KNOWN[28 * k:28 * k + 28]
        sheet('avm2_styles_%d' % (k + 1), [c for s in (1, 2, 3) for c in plain(n, style=s)])
        # the style only keeps the three fonts of one name apart
        q = plain(n, 'thin') + plain(n, 'thick', 1) + plain(n, hint=-1, style=2)
        sheet('avm2_hints_%d' % (k + 1), q)
    sheet('avm2_case', plain(CASE))
    mix = []
    for kw in (dict(col=0x808080), dict(col=0xC00000), dict(col=0xE0E0E0), dict(fit='pixel'), dict(fit='subpixel'), dict(thick=100), dict(sharp=200), dict(aa='normal'), dict(thick=-100, sharp=-200)):
        mix += plain(MIX, **kw)
    sheet('avm2_mix', mix)
    mix = []
    for kw in (dict(col=0xFFFFFF), dict(col=0x808080), dict(col=0xFF0000), dict(col=0xFFFFFF, fit='pixel')):
        mix += plain(MIX, **kw)
    sheet('avm2_mix_dark', mix, paper=0)
    # which colours take the ramp of light text; the same sheet on both papers, and as "Impact"
    grey = sorted(set(range(0, 256, 12)) | set(range(0x44, 0x64, 2)))
    cols = [v * 0x10101 for v in grey]
    cols += [v << 16 for v in (0x80, 0xC0, 0xE0, 0xFF)] + [v << 8 for v in (0x40, 0x60, 0x68, 0x70, 0x78, 0x80, 0x88, 0x90, 0xA0, 0xC0, 0xFF)] + [v for v in (0x80, 0xC0, 0xFF)]
    cols += [0x0066CC, 0x0060CC, 0x005CCC, 0x0058CC, 0x0050CC, 0x006680, 0x006640, 0x0066FF, 0x3366CC, 0x3333FF, 0xFF3300, 0xFF1000, 0xFF2000, 0xFF0033, 0xFF0066, 0xFF00FF]
    cols += [0xFFFF00, 0x00FFFF, 0x454545, 0x4F2B08, 0x990000, 0x996600, 0x663399, 0x336699, 0x669933]
    cols = cols[:84]
    for nm, paper in (('white', 0xFFFFFF), ('black', 0)):
        sheet('avm2_colors_' + nm, [('%06X' % c, 'Zzyzx', 'medium', 0, None, dict(col=c)) for c in cols], paper=paper)
    for n in ('Impact', 'Arial', 'Verdana', 'Times New Roman', 'Zzyzx'):
        sheet('avm2_alone_' + n.split()[0].lower(), plain([n]))
