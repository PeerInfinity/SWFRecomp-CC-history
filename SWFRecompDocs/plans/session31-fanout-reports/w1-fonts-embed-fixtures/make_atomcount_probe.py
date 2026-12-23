#!/usr/bin/env python3
"""TextLine.atomCount probe: upstream avm2/textline_raw_text_length/test.swf with two ABC
strings replaced: the property `rawTextLength` becomes `atomCount`, and the text "abcd"
(the "No line break" case) becomes "A<U+1F600>B" (4 UTF-16 units, 3 code points). The trace
labels still say rawTextLength=. Usage: make_atomcount_probe.py <in.swf> <out.swf>
"""
import struct
import sys
import zlib
d = open(sys.argv[1], 'rb').read()
b = zlib.decompress(d[8:]) if d[:3] == b'CWS' else d[8:]
o = (5 + 4 * (b[0] >> 3) + 7) // 8 + 4
out = b[:o]
while o < len(b):
    h, = struct.unpack_from('<H', b, o)
    o += 2
    code, n = h >> 6, h & 63
    if n == 63:
        n, = struct.unpack_from('<I', b, o)
        o += 4
    t = b[o:o + n]
    o += n
    if code == 82:
        for x, y in (('rawTextLength', 'atomCount'), ('abcd', 'A\U0001F600B')):
            x, y = x.encode(), y.encode()
            x, y = bytes([len(x)]) + x, bytes([len(y)]) + y
            assert t.count(x) == 1, (x, t.count(x))
            t = t.replace(x, y)
    out += struct.pack('<HI', code << 6 | 63, len(t)) + t
open(sys.argv[2], 'wb').write(b'FWS' + d[3:4] + struct.pack('<I', len(out) + 8) + out)
