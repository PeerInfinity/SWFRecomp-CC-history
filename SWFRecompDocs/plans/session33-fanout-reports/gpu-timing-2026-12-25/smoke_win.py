"""smoke_win.py <frames> <page>... : run each page on the real GPU to <frames> frames (at most 60 s) and print frames, heap and console errors."""
import sys, time
from playwright.sync_api import sync_playwright
N = int(sys.argv[1])
Q = "()=>[window.__swfPerf?__swfPerf.frames:-1,(typeof HEAPU8!='undefined'?HEAPU8.length:(window.Module&&Module.HEAPU8?Module.HEAPU8.length:0))/1048576]"
with sync_playwright() as p:
    b = p.chromium.launch(headless=False, args=['--enable-unsafe-webgpu', '--ignore-gpu-blocklist'])
    for n in sys.argv[2:]:
        pg = b.new_page(viewport={'width': 900, 'height': 760}); log = []
        pg.on('console', lambda m: log.append(m.text[:200])); pg.on('pageerror', lambda e: log.append('PAGEERROR ' + str(e)[:300]))
        pg.goto('http://localhost:8010/examples/smoke/' + n + '/index.html?perfhud=1', wait_until='load'); pg.wait_for_timeout(3000)
        pg.evaluate("()=>{const e=document.getElementById('btn-run'); if(e) e.click(); else if(window.runSwf) window.runSwf()}")
        t = time.time(); seen = []
        while time.time() - t < 60:
            pg.wait_for_timeout(500); f, h = pg.evaluate(Q); seen.append((f, round(h)))
            if f >= N or (f < 0 and time.time() - t > 6): break
        bad = [l for l in log if any(w in l.lower() for w in ('error', 'memory', 'abort', 'undefined symbol', 'pageerror'))]
        print(n, 'frames', seen[-1][0], 'in %.0f s' % (time.time() - t), 'heap MB', seen[0][1], '->', seen[-1][1], '| console lines', len(log), 'bad', bad[:4], flush=True); pg.close()
    b.close()
