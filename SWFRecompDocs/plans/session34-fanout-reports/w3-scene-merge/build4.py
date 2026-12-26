"""build4.py LIST JOBS CONFIGS BUDGET: keeps builds of each test for the configs (one worker does all configs of a test)."""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.argv0 = sys.argv[0]; lst, jobs, cfgs, budget = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(','), float(sys.argv[4])
B = '-DHIGH_SCAN=2 -DHIGH_SCENE=2 -DEXACT_BLEND=2'
PATCHED, CLEAN = os.path.abspath(os.environ.get('PATCHED', '.')), os.path.abspath(os.environ.get('CLEAN', '../clean'))   # the two source trees
C = dict(mg=(PATCHED, ''), cg=(CLEAN, ''), mb=(PATCHED, B), cb=(CLEAN, B), mc=(PATCHED, B + ' -DRENDER_COUNTERS'), cc=(CLEAN, B + ' -DRENDER_COUNTERS -DRENDER_CALLGRIND'))
here = os.path.dirname(os.path.abspath(__file__))
src = open(here + '/keep.py').read(); HOOK = src.split("HOOK = '''")[1].split("'''")[0]
tests = [l.split('#')[0].strip() for l in open(lst)]; tests = [t for t in tests if t]
K = os.path.abspath(os.environ.get('KEPT', 'kept')); t0 = time.time(); made = [0]
def one(t):
    s, n = t.split('/', 1) if not t.startswith('from_gnash') else t.rsplit('/', 1)
    for c in cfgs:
        d = f'{K}/{c}/{t}'; repo, x = C[c]
        if os.path.exists(d + '/run.json') and os.path.exists(d + '/test_run'): continue
        if time.time() - t0 > budget: return
        os.makedirs(d, exist_ok=True)
        e = dict(os.environ, SWF_KEEP_BUILD_DIR=d, KEEP_NORUN='1', SWFRECOMP_EXTRA_DEFINES=x, SWFRECOMP_COMPILE_TIMEOUT='2400', PATH=here + '/bin:' + os.environ['PATH'])
        T = os.environ.get('BENCH') or f'{repo}/ruffle-tests/tests/swfs/{s}'
        q = subprocess.run([sys.executable, '-c', HOOK, f'--tests-dir={T}', f'--test={n}', '--mode=graphics', '--images', f'--json={d}/res.json'], cwd=repo, env=e, capture_output=True, text=True)
        if not os.path.exists(d + '/run.json'): print('FAILED', c, t, (q.stdout + q.stderr)[-300:], flush=True)
        else: made[0] += 1
with ThreadPoolExecutor(jobs) as p: list(p.map(one, tests))
print('made', made[0], {c: sum(os.path.exists(f'{K}/{c}/{t}/test_run') for t in tests) for c in cfgs}, 'of', len(tests), round(time.time() - t0), 's', flush=True)
