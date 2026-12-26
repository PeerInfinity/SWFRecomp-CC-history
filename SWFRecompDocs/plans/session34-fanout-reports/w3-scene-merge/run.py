"""run.py KEPT LABEL OUT "ENV=.. ENV=.." LIST JOBS [--rebuild RUNTIME_SRC_FILE]: runs kept builds under an environment; pictures to OUT/LABEL/<suite>/<test>/x.png and the filtered trace's md5.
--rebuild: first compiles that render_webgpu.c with each dir's own command line and links to test_run.LABEL (the old one stays)."""
import json, os, re, subprocess, sys, time, hashlib, shutil
from concurrent.futures import ThreadPoolExecutor
K, label, out, envs, lst, jobs = sys.argv[1:7]; jobs = int(jobs)
src = sys.argv[sys.argv.index('--rebuild') + 1] if '--rebuild' in sys.argv else None
tag = sys.argv[sys.argv.index('--bin') + 1] if '--bin' in sys.argv else (os.path.basename(label).split('.')[0] if src else None)
E = dict(x.split('=', 1) for x in envs.split())
tests = [l.strip() for l in open(lst) if l.strip()] if os.path.exists(lst) else lst.split(',')
S = os.path.dirname(os.path.abspath(__file__)); t0 = time.time(); bad = []
def one(t):
    d = f'{K}/{t}'
    if not os.path.exists(d + '/run.json') or not os.path.exists(d + '/test_run'): bad.append((t, 'no build')); return
    exe = d + '/test_run'
    if tag: exe = f'{d}/test_run.{tag}'
    if src:
        a = open(d + '/cc.args').read().split('\0')[:-1]; inc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(src))))
        a = [re.sub(r'/[^ ]*/SWFModernRuntime(?=/|$)', inc, x) for x in a]
        shutil.copy(src, f'{d}/rw_{tag}.c_'); os.replace(f'{d}/rw_{tag}.c_', f'{d}/rw_{tag}.c'); a[a.index('render_webgpu.c')] = f'rw_{tag}.c'
        a[a.index('-o') + 1] = f'render_webgpu.{tag}.o'
        e = dict(os.environ, CCACHE_NOHASHDIR='1', CCACHE_BASEDIR='/tmp', CCACHE_SLOPPINESS='include_file_mtime,include_file_ctime,time_macros,locale')
        r = subprocess.run(['/usr/bin/ccache'] + a, cwd=d, env=e, capture_output=True, text=True)
        if r.returncode: bad.append((t, r.stderr[-600:])); return
        l = open(d + '/link.args').read().split('\0')[:-1]
        l = [x.replace('/render_webgpu.o', f'/render_webgpu.{tag}.o') for x in l]; l[l.index('-o') + 1] = exe
        r = subprocess.run(['/usr/bin/gcc'] + l, cwd=d, capture_output=True, text=True)
        if r.returncode: bad.append((t, r.stderr[-600:])); return
    j = json.load(open(d + '/run.json')); o = f'{out}/{label}/{t}'; os.makedirs(o, exist_ok=True)
    e = dict(os.environ, TZ='NPT-5:45', LP_NUM_THREADS='1'); e.update(j['env']); e['CAPTURE_OUTPUT_DIR'] = o; e.update(E)
    try: r = subprocess.run([exe] + ([j['event']] if j['event'] else []), cwd=o, env=e, capture_output=True, timeout=120)
    except subprocess.TimeoutExpired: bad.append((t, 'timeout')); return
    open(o + '/trace.md5', 'w').write(hashlib.md5(r.stdout).hexdigest() + f' {r.returncode}\n')
    if '--err' in sys.argv: open(o + '/err.txt', 'wb').write(r.stderr)
with ThreadPoolExecutor(jobs) as p: list(p.map(one, tests))
for b in bad: print('BAD', *b)
print(label, len(tests) - len(bad), 'of', len(tests), round(time.time() - t0, 1), 's')
