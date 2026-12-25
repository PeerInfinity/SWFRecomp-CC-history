#!/usr/bin/env python3
"""strip_said.py in.swf out.swf N: turn the last N calls of `said(i, o)` in a probe into three pops.

Those calls run in the constructor and ask for the default projection. Under the picture
wrapper (run_image.py) Flash answers them with an eye half a 72 px stage wide, which a SWF that
is the root never sees (turned_layers.lnx.txt, a direct run). The picture does not change.
callpropvoid said, 2 = 4f <u30> 02 -> 29 29 29 (pop) with 02 (nop) for what is left over.
"""
import re, struct, sys, zlib

src, dst, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
raw = open(src, 'rb').read()
body = bytearray(zlib.decompress(raw[8:]) if raw[:3] == b'CWS' else raw[8:])


def u30(b, p):
    v = s = 0
    while True:
        c = b[p]; p += 1
        v |= (c & 0x7F) << s; s += 7
        if not c & 0x80:
            return v, p


# DoABC (tag 82): the constant pool gives the multiname of "said".
p = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
while True:
    h, = struct.unpack_from('<H', body, p); p += 2
    code, size = h >> 6, h & 63
    if size == 63:
        size, = struct.unpack_from('<I', body, p); p += 4
    if code == 82:
        break
    p += size
end = p + size
q = body.index(0, p + 4) + 1 + 4
for _ in range(3):   # ints, uints, doubles
    c, q = u30(body, q)
    if _ < 2:
        for _i in range(max(c - 1, 0)): _v, q = u30(body, q)
    else:
        q += 8 * max(c - 1, 0)
c, q = u30(body, q); strings = [b'']
for _ in range(c - 1):
    k, q = u30(body, q); strings.append(bytes(body[q:q + k])); q += k
c, q = u30(body, q)
for _ in range(c - 1): q += 1; _v, q = u30(body, q)
c, q = u30(body, q)
for _ in range(c - 1):
    k, q = u30(body, q)
    for _i in range(k): _v, q = u30(body, q)
c, q = u30(body, q); idx = []
for i in range(1, c):
    kind = body[q]; q += 1
    args = {7: 2, 13: 2, 15: 1, 16: 1, 17: 0, 18: 0, 9: 2, 14: 2, 27: 1, 28: 1}.get(kind)
    if args is None:   # TypeName
        _v, q = u30(body, q); k, q = u30(body, q); args = k
    vals = []
    for _ in range(args): v, q = u30(body, q); vals.append(v)
    name = vals[1] if kind in (7, 13) else vals[0] if kind in (15, 16, 9, 14) else 0
    if strings[name] == b'said': idx.append(i)
sites = []
for i in idx:
    enc = b'\x4f' + (bytes([i]) if i < 128 else bytes([i & 127 | 128, i >> 7])) + b'\x02'
    sites += [(m.start(), len(enc)) for m in re.finditer(re.escape(enc), bytes(body[q:end]))]
sites.sort()
print(len(sites), 'calls of said, the last', n, 'removed')
for at, k in sites[-n:]:
    body[q + at:q + at + k] = b'\x29\x29\x29' + b'\x02' * (k - 3)
open(dst, 'wb').write(b'CWS' + raw[3:8] + zlib.compress(bytes(body), 9))
