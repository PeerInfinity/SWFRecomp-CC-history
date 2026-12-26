"""counts.py BINDIR [names...]: per-frame counters of the bench binaries (mean of frames 5 on), in the four
settings. BINDIR/<movie>/test_run is built with -DRENDER_COUNTERS (see the report). Dawn's null backend: nothing is
drawn, only counted. Columns: draws, vertices, buffer KB written, passes, copies, k px copied."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
d, names = sys.argv[1], sys.argv[2:] or sorted(n for n in os.listdir(sys.argv[1]) if os.path.exists(f'{sys.argv[1]}/{n}/test_run'))
SET = (('off', '0', '0', '2'), ('scene', '1', '0', '2'), ('blend', '0', '1', '2'), ('both', '1', '1', '2'), ('Fast', '1', '1', '0'))
def run(a):
    n, (l, s, b, h) = a
    e = dict(os.environ, RENDER_NULL='1', SWF_PARTIAL_UPLOAD='1', SWF_HIGH_SCENE=s, SWF_EXACT_BLEND=b, SWF_HIGH_SCAN=h)
    t = subprocess.run(['./test_run'], cwd=f'{d}/{n}', env=e, capture_output=True, text=True, errors='replace').stderr
    r = [dict(re.findall(r'(\w+)=(\d+)', x)) for x in t.splitlines() if x.startswith('RC ')][5:14]
    m = lambda k: sum(int(x.get(k, 0)) for x in r) / max(len(r), 1)
    return f'{n:24} {l:6} {m("draw"):7.0f} {m("verts"):9.0f} {(m("wbB") + m("wtB")) / 1024:9.0f} {m("pass"):6.0f} {m("copy"):6.1f} {m("copyPx") / 1000:9.1f}'
print(f'{"movie":24} {"":6} {"draws":>7} {"verts":>9} {"KB":>9} {"passes":>6} {"copies":>6} {"k px":>9}')
with ThreadPoolExecutor(3) as p:
    for x in p.map(run, [(n, s) for n in names for s in SET]): print(x, flush=True)
