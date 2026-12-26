#!/usr/bin/env python3
"""set_low.py <test dir> <new dir>: the AVM1 movie with a first action _root._quality = "LOW", to be photographed without the window pin."""
import shutil, struct, sys, zlib
from pathlib import Path
sys.path.insert(0, 'ruffle-tests/tests/swfs/regression/_lib')
import avm1asm as A
s, o = Path(sys.argv[1]), Path(sys.argv[2])
b = (s / 'test.swf').read_bytes()
d = b[8:] if b[:1] == b'F' else zlib.decompress(b[8:])
p = (5 + 4 * (d[0] >> 3) + 7) // 8 + 4
while True:                                    # behind FileAttributes, metadata and the background
    h, = struct.unpack_from('<H', d, p); c, n, q = h >> 6, h & 63, p + 2
    if n == 63: n, = struct.unpack_from('<I', d, q); q += 4
    if c == 69: assert not d[q] & 8, 'AVM2'
    if c not in (69, 77, 9): break
    p = q + n
d = d[:p] + A.do_action(A.set_member(A.get_path('_root'), '_quality', 'LOW')) + d[p:]
o.mkdir(parents=True, exist_ok=True)
(o / 'test.swf').write_bytes(b'FWS' + b[3:4] + struct.pack('<I', len(d) + 8) + d)
(o / 'test.toml').write_text((s / 'test.toml').read_text()); (o / 'output.txt').touch()
