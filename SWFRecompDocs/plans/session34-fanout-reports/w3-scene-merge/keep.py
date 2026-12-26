"""keep.py REPO OUT TESTLIST SHARD/N JOBS: build each test with SWFRECOMP_EXTRA_DEFINES, keep the dir, record how it ran. No duplicate work: a dir with run.json is skipped."""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
repo, out, lst, jobs = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
budget = float(sys.argv[5]) if len(sys.argv) > 5 else 1e9
tests = [l.split('#')[0].strip() for l in open(lst)]; tests = [t for t in tests if t]
HOOK = '''
import sys, json, os
sys.path.insert(0, "ruffle-tests")
import verify_output as v
r = v.run_binary
first = [1]
def rb(build_dir, event_file=None, extra_env=None):
    if first:
        first.clear()
        json.dump({"event": str(event_file) if event_file else None, "env": extra_env or {}}, open(str(build_dir) + "/run.json", "w"))
        if os.environ.get("KEEP_NORUN"): return ("", 0, "")
    return r(build_dir, event_file=event_file, extra_env=extra_env)
v.run_binary = rb
v._rerun_subtest_variants = lambda *a, **k: None
sys.argv = ["verify_output.py"] + sys.argv[1:]
v.main()
'''
t0 = time.time()
def one(t):
    s, n = t.split('/', 1); d = f'{out}/{t}'
    if os.path.exists(d + '/run.json'): return
    if time.time() - t0 > budget: return
    os.makedirs(d, exist_ok=True)
    e = dict(os.environ, SWF_KEEP_BUILD_DIR=d, KEEP_NORUN='1', PATH=os.path.dirname(os.path.abspath(__file__)) + '/bin:' + os.environ['PATH'])
    q = subprocess.run([sys.executable, '-c', HOOK, f'--tests-dir={repo}/ruffle-tests/tests/swfs/{s}', f'--test={n}', '--mode=graphics', '--images', f'--json={d}/res.json'], cwd=repo, env=e, capture_output=True, text=True)
    if not os.path.exists(d + '/run.json'): print('FAILED', t, (q.stdout + q.stderr)[-300:], flush=True)
with ThreadPoolExecutor(jobs) as p: list(p.map(one, tests))
print('done', sum(os.path.exists(f'{out}/{t}/run.json') for t in tests), 'of', len(tests), round(time.time() - t0), 's')
