#!/usr/bin/env python3
"""Probes of w7-align-zones: "advanced" text whose font has alignment zones, beside the same font with its zones emptied.
  make_probes.py <repo root> <output dir>          (needs the mirrors of avm2 and fonts)
Fonts, all DefineFont3 of the corpus (open licences): Noto Sans (hint medium) of avm2/edittext_font_size, Source Code Pro
(thin) and Source Code Pro Bold (thick) of fonts/embed_matching/fallback_preferences. "nz" .. = its own zones, "ne" .. =
the same tag with every number 0 and the mask empty. All movies: black on white, HIGH, 1000 x 1000.

zone_sizes (both VMs): a row per size 8 .. 48, columns nz none, pixel, subpixel, ne none, pixel.
zone_pens (both VMs): "HoTl" of nz at sizes 8 .. 32, moved by 0, .1 .. .9 px in x and y, for none, pixel, subpixel.
zone_parts (AVM2): Noto Sans with one part of its zones changed (PARTS), at 12, 17, 24, 33 px, none and pixel.
zone_hints (AVM2): sizes 8 .. 48, "none": thin with zones, without; thick with, without; Noto Sans with hint 0 and 2.
zone_static (both VMs): static text with CSMTextSettings: a row per size and fit, moved by tenths; then thickness and
  sharpness; then "Hx" of 100 .. 190 px, for the size from which "advanced" text is aliased.
zone_big (AVM2): fields of 100 px, scaled 1.0 .. 1.9."""
import struct
import sys
from pathlib import Path

ROOT, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
W5 = ROOT / 'ruffle-tests/tests/swfs/regression/avm1_advanced_text/make_probes.py'
exec(compile(W5.read_text().split('\nadv1()\n')[0], str(W5), 'exec'))   # field1, field2, static_text, movie2, wrap ..
import zlib  # noqa: E402

SW = ROOT / 'ruffle-tests/tests/swfs'


def corpus(path):
    b = (SW / path).read_bytes()
    d = b[8:] if b[:1] == b'F' else zlib.decompress(b[8:])
    p, F, Z = (5 + 4 * (d[0] >> 3) + 7) // 8 + 4, {}, {}
    while p < len(d):
        h, = struct.unpack_from('<H', d, p)
        p, c, n = p + 2, h >> 6, h & 63
        if n == 63:
            n, = struct.unpack_from('<I', d, p)
            p += 4
        if c in (73, 75):
            (Z if c == 73 else F)[struct.unpack_from('<H', d, p)[0]] = d[p:p + n]
        p += n
    return F, Z


def f16(v):
    """A number as the fonts hold it: v = m / 1024 * 2 ** (e - 16), no hidden bit; the largest m."""
    if v == 0:
        return 0
    e = 16
    while abs(v) * 2 ** (16 - e) < .5:
        e -= 1
    while abs(v) * 2 ** (16 - e) >= 1:
        e += 1
    return (0x8000 if v < 0 else 0) | e << 10 | int(round(abs(v) * 2 ** (16 - e) * 1024))


def un16(w):
    return (w & 1023) / 1024 * 2.0 ** ((w >> 10 & 31) - 16)


def zones(z, change=None, hint=None):
    out, q = bytes([(z[2] >> 6 if hint is None else hint) << 6]), 3
    while q < len(z):
        w, m = struct.unpack_from('<4H', z, q + 1), z[q + 9]
        if change:
            w, m = change([un16(v) for v in w], m)
            w = [f16(v) for v in w]
        out, q = out + b'\2' + struct.pack('<4HB', *w, m), q + 10
    return out


noto, notoz = (q[1] for q in corpus('avm2/edittext_font_size/test.swf'))
F6, Z6 = corpus('fonts/embed_matching/fallback_preferences/test.swf')


def empty(w, m):
    return [0] * 4, 0


PARTS = {   # w = x edge, y base line, x range, y range; m: 1 x, 2 y
    'nz': None, 'ne': empty,
    'px': lambda w, m: (w, 1),                              # the mask says x only
    'py': lambda w, m: (w, 2),                              # .. y only
    'p0': lambda w, m: (w, 0),
    'h1': lambda w, m: ([w[0], w[1], w[2], w[3] * 1.1], m),   # the height 10 % more
    'h0': lambda w, m: ([w[0], w[1], w[2], 0], m),
    'b1': lambda w, m: ([w[0], .05, w[2], w[3]], m),        # the base line .05 em up
    'x1': lambda w, m: ([w[0] + .03, w[1], w[2], w[3]], m),   # the stem .03 em further right
    'r0': lambda w, m: ([w[0], w[1], 0, w[3]], m),          # no x range
    'r1': lambda w, m: ([w[0], w[1], w[2] * 1.1 if w[2] else .3, w[3]], m),
}
ALL, FID = [], {}


def add(name, font, zone, change=None, hint=None):
    n = 5 + font[4]
    cid = 1 + len(ALL)
    FID[name] = cid
    nm = name.encode() + b'\0'
    ALL.append((name, font[2:4] + bytes([len(nm)]) + nm + font[n:], zones(zone, change, hint)))


for k, v in PARTS.items():
    add(k, noto, notoz, v)
add('tz', F6[1], Z6[1])
add('te', F6[1], Z6[1], empty)
add('kz', F6[5], Z6[5])
add('ke', F6[5], Z6[5], empty)
add('n0', noto, notoz, None, 0)
add('n2', noto, notoz, None, 2)


def defs(names):
    return b''.join(tag(75, struct.pack('<H', FID[n]) + f) + tag(73, struct.pack('<H', FID[n]) + z) for n, f, z in ALL if n in names)


def used(fields):
    return {o['font'] for o in fields}


def avm1(name, fields, extra=b'', head=b''):
    s = b''.join(field1(path('_root'), ('_root',), 'f%d' % i, 1000 + i, o) for i, o in enumerate(fields))
    body = tag(12, set_member(path('_root'), '_quality', 'HIGH') + s + a1.trace_str('ok') + a1.STOP + b'\0')
    save(name, wrap(8, 1000, 1000, defs(used(fields)) + extra + head + body + a1.show_frame(), 1, 0))


def avm2(name, fields, extra=b'', head=b''):
    globals()['DEFS'] = b''
    movie2(name, 1000, 1000, lambda m, c: adv2(m, c, lambda: fields), defs(used(fields)) + extra, head)


def sizes():
    y = 8
    for z in SIZES:
        for x, font, fit in ((10, 'nz', 'none'), (205, 'nz', 'pixel'), (400, 'nz', 'subpixel'), (595, 'ne', 'none'), (790, 'ne', 'pixel')):
            yield dict(text='Hagfox', font=font, size=z, x=x, y=y, aa='advanced', fit=fit)
        y += int(z * 1.3) + 5


def pens():
    y = 8
    for fit in ('none', 'pixel', 'subpixel'):
        for z in (8, 11, 12, 14, 16, 20, 24, 32):
            for i in range(10):
                yield dict(text='HoTl', font='nz', size=z, x=10 + i * 95 + i / 10, y=y + i / 10, aa='advanced', fit=fit, w=94)
            y += int(z * 1.3) + 5


def parts():
    y = 8
    for fit in ('none', 'pixel'):
        for z in (12, 17, 24, 33):
            for i, k in enumerate(PARTS):
                yield dict(text='Hoa', font=k, size=z, x=5 + i * 90, y=y, aa='advanced', fit=fit, w=89)
            y += int(z * 1.4) + 8


def hint_rows():
    y = 8
    for z in SIZES:
        for i, k in enumerate(('tz', 'te', 'kz', 'ke', 'n0', 'n2')):
            yield dict(text='Hoxl', font=k, size=z, x=5 + i * 165, y=y, aa='advanced', fit='none', w=164)
        y += int(z * 1.3) + 5


def big():
    for i in range(10):
        k = 1 + i / 10
        yield dict(text='H', font='nz', size=100, x=10 + i % 5 * 180, y=10 + i // 5 * 260, aa='advanced', fit='none', w=110, sx=k, sy=k)


def static(first):
    """(definitions, places) of the static texts; character ids from `first` on."""
    d, h, n = b'', b'', 0

    def one(text, font, size, x, y, fit, thick=0.0, sharp=0.0):
        nonlocal d, h, n
        cid = first + n
        t = dict((k, f) for k, f, _ in ALL)[font]
        d += static_text(cid, FID[font], b'\0\0' + t, text, size)
        d += tag(74, struct.pack('<HBffB', cid, 1 << 6 | fit << 3, thick, sharp, 0))
        h += place(1 + n, cid, int(round(x * 20)), int(round(y * 20)))
        n += 1
    y = 5
    for fit in (0, 1, 2):
        for z in (9, 12, 15, 20, 28):
            for i in range(10):
                one('HoTl', 'nz' if i < 8 else 'ne', z, 5 + i * 95 + i / 10, y + i / 10, fit)
            y += int(z * 1.3) + 5
    for z in (12, 24):
        for i, (t, s) in enumerate(((-200, 0), (-100, 0), (100, 0), (200, 0), (0, -400), (0, -200), (0, 200), (0, 400), (100, 200), (-100, -200))):
            one('Hago', 'nz', z, 5 + i * 95, y, 0, float(t), float(s))
        y += int(z * 1.3) + 5
    x, y = 5, y + 5
    for z in (100, 120, 126, 128, 140, 150, 160, 170, 180, 190):
        w = int(z * .75) + 8
        if x + w > 990:
            x, y = 5, y + 160
        one('H', 'nz', z, x, y, 0)
        x += w
    return d, h


for n, fields in (('zone_sizes', sizes), ('zone_pens', pens)):
    avm1('avm1_' + n, list(fields()))
    avm2('avm2_' + n, list(fields()))
avm2('avm2_zone_parts', list(parts()))
avm2('avm2_zone_hints', list(hint_rows()))
avm2('avm2_zone_big', list(big()))
sd, sh = static(100)
avm1('avm1_zone_static', [], defs({'nz', 'ne'}) + sd, sh)
avm2('avm2_zone_static', [], defs({'nz', 'ne'}) + sd, sh)
