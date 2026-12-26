"""cg.py BINDIR JOBS OUT [settings] [names...]: callgrind instructions per frame (frames 4 on), Dawn's null backend.
settings: off,scene,blend,both,Fast. The numbers are of the whole process, Dawn included, but only a
part of Dawn's work is what a browser does; compare the settings, not the sums."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
d, jobs, out, sets, names = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4].split(','), sys.argv[5:]
S = dict(off=('0', '0', '2'), scene=('1', '0', '2'), blend=('0', '1', '2'), both=('1', '1', '2'), Fast=('1', '1', '0'))
os.makedirs(out, exist_ok=True)
def run(a):
    n, s = a; sc, bl, hs = S[s]
    e = dict(os.environ, RENDER_NULL='1', SWF_PARTIAL_UPLOAD='1', SWF_HIGH_SCENE=sc, SWF_EXACT_BLEND=bl, SWF_HIGH_SCAN=hs)
    t = subprocess.run(['valgrind', '--tool=callgrind', f'--callgrind-out-file={out}/{n}.{s}.cg', './test_run'], cwd=f'{d}/{n}', env=e, capture_output=True, text=True, errors='replace').stderr
    tot = sum(map(int, re.findall(r'^(?:totals|summary): (\d+)', open(f'{out}/{n}.{s}.cg').read(), re.M)[-1:]))
    fr = len([x for x in t.splitlines() if x.startswith('RC ')])
    return f'{n:24} {s:6} total {tot / 1e6:9.1f} M  RC lines {fr}'
with ThreadPoolExecutor(jobs) as p:
    for x in p.map(run, [(n, s) for n in names for s in sets]): print(x, flush=True)
