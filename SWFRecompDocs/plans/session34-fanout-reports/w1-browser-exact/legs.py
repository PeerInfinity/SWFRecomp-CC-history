"""legs.py CAPTURE_ROOT A B [--golden]: pictures of two render_canary captures that differ.
Per picture: px that differ, px more than 3 levels apart, largest difference; with --golden also px off
(any, > 3) and the sum of the differences against the expected picture, for A and for B, and at the end
how many have more px over 3 levels off in B (session 33's count)."""
import glob, json, os, pathlib, sys
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[4]
if not (ROOT / 'ruffle-tests').is_dir(): ROOT = pathlib.Path.cwd()
C, a, b = sys.argv[1:4]
gold = '--golden' in sys.argv
L = lambda p: np.array(Image.open(p).convert('RGB')).astype(int)
same = n = worse = have = 0
rows = []
for p in sorted(glob.glob(f'{C}/{b}/**/*.png', recursive=True)):
    r = os.path.relpath(p, f'{C}/{b}'); q = f'{C}/{a}/{r}'
    if not os.path.exists(q): continue
    n += 1
    A, B = L(q), L(p)
    g = ROOT / 'ruffle-tests/tests/swfs' / (r[:-4] + '.expected.png')
    G = L(g) if g.exists() else None
    if G is not None and G.shape != A.shape: G = None
    f = lambda X: (int((abs(X - G).max(2) > 0).sum()), int((abs(X - G).max(2) > 3).sum()), int(abs(X - G).sum()))
    if G is not None: have += 1
    if A.shape == B.shape and (A == B).all(): same += 1; continue
    d = abs(A - B).max(2) if A.shape == B.shape else np.array([[999]])
    x = (f(A), f(B)) if G is not None else None
    if x and x[1][1] > x[0][1]: worse += 1
    rows.append((r, int((d > 0).sum()), int((d > 3).sum()), int(d.max()), x))
for r in sorted(rows, key=lambda r: -r[1]):
    print(f'{r[0]:62} {r[1]:7} {r[2]:6} {r[3]:4}', ('' if not r[4] else f'  golden: {r[4][0]} -> {r[4][1]}') if gold else '')
print(f'{n} pictures in both, {same} equal, {n - same} differ; {have} with a golden, {worse} have more px > 3 off in {b}')
ta, tb = ({m['test']: (m.get('trace_status'), m.get('image_status')) for m in (json.load(open(f)) for f in glob.glob(f'{C}/{l}/**/meta.json', recursive=True))} for l in (a, b))
for t in sorted(set(ta) & set(tb)):
    if ta[t] != tb[t]: print('VERDICT', t, ta[t], '->', tb[t])
print(f'{len(set(ta) & set(tb))} tests in both')
