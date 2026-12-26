#!/usr/bin/env python3
"""Near ties of "advanced" text. From anywhere:  make_probes.py <repo root> <history repo root> <output dir>
(needs the mirrors of avm2 and fonts). One movie per glyph pair and movie version, 1000 x 1000, HIGH, black on white.
Columns: the field stands at x = 10 + 49 i + i / 20 px, i = 0 .. 19 (every twip of a px). Rows: first gridFitType "pixel"
at the sizes SZ, then "subpixel" at SUB. Font: Noto Sans of avm2/edittext_font_size with its own zones ("nz").
ties_<pair>_as3: AVM2, version of movie2(); ties_<pair>_v8 .. _v13: AVM1 of that SWF version.
same_<n>: fonts with the same outlines, "Hagfox" 12 and 17 px, "pixel": which font's zones count.
  1 nz only, 2 ne (zones emptied) only, 3 nz defined and used first then ne, 4 ne first then nz, 5 defined nz, ne but ne used first."""
import sys
from pathlib import Path
R, H, O = (Path(a).resolve() for a in sys.argv[1:4])
P = H / 'SWFRecompDocs/plans/session33-fanout-reports/w7-align-zones/make_probes.py'
sys.argv = [str(P), str(R), str(O)]
exec(compile(P.read_text().split("\nfor n, fields in (('zone_sizes'")[0], str(P), 'exec'))
SZ, SUB = (9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 24, 28), (10, 12, 14, 17, 20, 24)


def ties(t):
    y = 5
    for fit, zs in (('pixel', SZ), ('subpixel', SUB)):
        for z in zs:
            for i in range(20):
                yield dict(text=t, font='nz', size=z, x=10 + i * 49 + i / 20, y=y, aa='advanced', fit=fit, w=48)
            y += int(z * 1.3) + 5


def avm1v(name, v, fields, order=None):
    s = b''.join(field1(path('_root'), ('_root',), 'f%d' % i, 1000 + i, o) for i, o in enumerate(fields))
    body = tag(12, set_member(path('_root'), '_quality', 'HIGH') + s + a1.trace_str('ok') + a1.STOP + b'\0')
    save(name, wrap(v, 1000, 1000, (order or defs(used(fields))) + body + a1.show_frame(), 1, 0))


for t in ('Tl', 'gf', 'RS'):
    fs = list(ties(t))
    avm2('ties_%s_as3' % t, fs)
    for v in (8, 9, 10, 11, 12, 13):
        avm1v('ties_%s_v%d' % (t, v), v, fs)


def same(fonts):
    y = 10
    for f in fonts:
        for z in (12, 17):
            for i in range(8):
                yield dict(text='Hagfox', font=f, size=z, x=10 + i * 95 + i / 8, y=y, aa='advanced', fit='pixel', w=94)
            y += int(z * 1.3) + 5


CASES = {1: (['nz'], ['nz']), 2: (['ne'], ['ne']), 3: (['nz', 'ne'], ['nz', 'ne']), 4: (['ne', 'nz'], ['ne', 'nz']), 5: (['nz', 'ne'], ['ne', 'nz'])}
for n, (d, u) in CASES.items():
    fs = list(same(u))
    order = b''.join(defs([k]) for k in d)
    avm1v('same_%d_v8' % n, 8, fs, order)
    globals()['DEFS'] = b''
    movie2('same_%d_as3' % n, 1000, 1000, lambda m, c, fs=fs: adv2(m, c, lambda: fs), order, b'')
