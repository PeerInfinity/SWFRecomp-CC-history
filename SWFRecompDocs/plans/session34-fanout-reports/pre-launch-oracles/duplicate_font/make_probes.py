#!/usr/bin/env python3
"""visual/fonts/duplicate_font with its fonts renamed. make_probes.py <repo root> <output dir>
orig: as it is (both DefineFont3 are called "Impact"). same: both "Imqact". first / second: only that one renamed. two: "Imqact" and "Imract"."""
import struct, sys, zlib
from pathlib import Path
R, O = Path(sys.argv[1]), Path(sys.argv[2])
S = R / 'ruffle-tests/tests/swfs/visual/fonts/duplicate_font'
b = (S / 'test.swf').read_bytes()
d = b[8:] if b[:1] == b'F' else zlib.decompress(b[8:])
print('version', b[3])
T = []
at, p, n = [], (5 + 4 * (d[0] >> 3) + 7) // 8 + 4, 0
while p < len(d):
    h, = struct.unpack_from('<H', d, p); c, l, p = h >> 6, h & 63, p + 2
    if l == 63: l, = struct.unpack_from('<I', d, p); p += 4
    if c in (75, 88, 73, 74, 37, 11): print(c, l, d[p:p + 40])
    if c in (75, 88):
        i = d.find(b'Impact', p, p + l)
        if i >= 0: at.append((c, i))
    if c == 37:                                 # the HTML of a field names its font too
        i = d.find(b'Impact', p, p + l); T.append(i)
        print(d[p + 24:p + l])
    p += l
print(at)
f = [i for c, i in at if c == 75]
def out(name, ren):
    e = bytearray(d)
    for i, nm in ren.items():
        e[i:i + 6] = nm
        if T[f.index(i)] >= 0: e[T[f.index(i)]:T[f.index(i)] + 6] = nm
    # a DefineFontName tag keeps its text
    (O / name).mkdir(parents=True, exist_ok=True)
    (O / name / 'test.swf').write_bytes(b'FWS' + b[3:4] + struct.pack('<I', len(e) + 8) + bytes(e))
    (O / name / 'test.toml').write_text('num_ticks = 1\n\n[player_options]\nwith_renderer = { optional = false, quality = "low" }\n')
    (O / name / 'output.txt').touch()
out('orig', {})
if len(f) > 1:
    out('same', {f[0]: b'Imqact', f[1]: b'Imqact'}); out('first', {f[0]: b'Imqact'}); out('second', {f[1]: b'Imqact'}); out('two', {f[0]: b'Imqact', f[1]: b'Imract'})
