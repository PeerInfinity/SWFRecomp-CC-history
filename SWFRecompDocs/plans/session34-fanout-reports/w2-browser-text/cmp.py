"""cmp.py OUT A B [--golden] [-q]"""
import glob, os, sys, hashlib
import numpy as np
from PIL import Image
C, a, b = sys.argv[1:4]; gold = '--golden' in sys.argv; T = os.environ.get('SWFS', 'ruffle-tests/tests/swfs') + '/'   # the goldens
L = lambda p: np.array(Image.open(p).convert('RGB')).astype(int)
n = same = 0; rows = []; tr = 0
for p in sorted(glob.glob(f'{C}/{b}/**/*.png', recursive=True)):
    r = os.path.relpath(p, f'{C}/{b}'); q = f'{C}/{a}/{r}'
    if not os.path.exists(q): print('only in', b, r); continue
    n += 1
    if open(p, 'rb').read() == open(q, 'rb').read(): same += 1; continue
    A, B = L(q), L(p)
    if A.shape != B.shape: rows.append((r, -1, -1, -1, '')); continue
    d = abs(A - B).max(2); x = ''
    g = T + r[:-4] + '.expected.png'
    if gold and os.path.exists(g):
        G = L(g)
        if G.shape == A.shape: x = '  golden %d/%d -> %d/%d' % tuple(int((abs(X - G).max(2) > k).sum()) for X in (A, B) for k in (0, 3))
    rows.append((r, int((d > 0).sum()), int((d > 3).sum()), int(d.max()), x))
for r in sorted(rows, key=lambda r: -r[2]): print(f'{r[0]:64}{r[1]:7}{r[2]:7}{r[3]:5}{r[4]}')
for p in glob.glob(f'{C}/{b}/**/trace.md5', recursive=True):
    q = p.replace(f'{C}/{b}', f'{C}/{a}')
    if os.path.exists(q): 
        tr += 1
        if open(p).read() != open(q).read(): print('TRACE', os.path.relpath(p, f'{C}/{b}'))
print(f'{a} vs {b}: {n} pictures, {same} equal, {n - same} differ; {tr} traces')
