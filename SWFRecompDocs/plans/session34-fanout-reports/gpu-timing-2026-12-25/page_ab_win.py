#!/usr/bin/env python3
"""Per-frame CPU of several pages from the runtime's own ring (window.__swfPerf), interleaved.

raf_ab.py <out.json> <rounds> <warm_s> <run_s> <page> [<page> ...]   page = path under http://localhost:$RAF_PORT/
Prints, per page, the median of the per-round p50 (ms), its range, p95 and the frames per second.
RAF_CHROME=<path> uses that browser with the software GPU (correctness only, never for numbers)."""
import json, os, statistics as st, sys, time
from playwright.sync_api import sync_playwright
out, rounds, warm, run, pages = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5:]
port, chrome = os.environ.get('RAF_PORT', '8010'), os.environ.get('RAF_CHROME')
DRAIN = """()=>{const S=window.__swfPerf; if(!S) return null; const c=a=>S.cpu.length>=S.cap?a.slice(S.i).concat(a.slice(0,S.i)):a.slice();
return {frames:S.frames,cpu:c(S.cpu),bad:c(S.bad)}}"""
args = ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding']
if chrome: args += ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--no-sandbox', '--enable-features=Vulkan', '--use-vulkan=swiftshader']
res = {p: [] for p in pages}
with sync_playwright() as p:
    b = p.chromium.launch(headless=bool(chrome), executable_path=chrome, args=args)
    for r in range(rounds):
        for n in (pages if r % 2 == 0 else pages[::-1]):
            pg = b.new_page(viewport={'width': 900, 'height': 760}); log = []
            pg.on('console', lambda m: log.append(m.text[:200])); pg.on('pageerror', lambda e: log.append('PAGEERROR ' + str(e)[:200]))
            pg.goto(f'http://localhost:{port}/{n}', wait_until='load')
            pg.wait_for_function("(document.getElementById('btn-run')&&!document.getElementById('btn-run').disabled)||(window.Module&&Module.calledRun)", timeout=120000)
            pg.evaluate("()=>{const e=document.getElementById('btn-run'); if(e) e.click(); else window.runSwf()}")
            time.sleep(warm); D = pg.evaluate(DRAIN) or {'frames': 0}; last = first = D['frames']; t0 = time.time(); f = []
            while time.time() - t0 < run:   # the ring holds 120 frames, so read it every second
                time.sleep(1.0); D = pg.evaluate(DRAIN)
                if not D: break
                k = min(D['frames'] - last, len(D['cpu'])); last = D['frames']
                if k > 0: f += D['cpu'][-k:]
            wall0 = time.time() - t0
            if r == 0: pg.screenshot(path=os.path.join(os.path.dirname(out), 'pic_' + n.split('/')[2] + '_' + ''.join(c for c in n.split('perfbench=1')[-1] if c.isalnum()) + '.png'))
            wall = wall0; d = sorted(f)
            q = lambda z: d[min(len(d) - 1, int(z * len(d)))] if d else None
            res[n].append(dict(n=len(d), p50=q(.5), p95=q(.95), mean=sum(d) / len(d) if d else None, fps=(last - first) / wall, errors=[l for l in log if 'rror' in l][:4]))
            print(r, n, json.dumps(res[n][-1]), flush=True); pg.close()
    b.close()
json.dump(res, open(out, 'w'))
for n in pages:
    v = [x['p50'] for x in res[n] if x['p50'] is not None]
    if v: print(f"{n.split('/')[2] + ' ' + n.split('perfbench=1')[-1]:60s} p50 {st.median(v):7.2f} ms  [{min(v):.2f}..{max(v):.2f}]  p95 {st.median(x['p95'] for x in res[n]):7.2f}  fps {st.median(x['fps'] for x in res[n]):5.1f}")
