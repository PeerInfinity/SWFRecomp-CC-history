#!/usr/bin/env python3
"""game_ab_win.py <outdir> <rounds> <arm,arm> <game,...> : games on the real GPU, one arm against the other, interleaved.

An arm is folder:key=value:key=value, e.g. s34:edges=accurate:scene=1:blend=1.

Pages: http://localhost:8010/demo.html?test=wasm_probes/scangames/<arm>/<game>&perfhud=1, in normal speed (not perfbench).
Each game is started, driven into play (STEPS: seconds since Run, action, place as a part of the canvas), and
measured in its window. Prints CPU ms per frame, the longest frames, frames delivered per second and the share of late
frames (interval more than 1.5 times the movie's). Pictures are taken at the ends of the window, of the page only."""
import json, os, statistics as st, sys, time
from playwright.sync_api import sync_playwright
out, rounds, arms, games = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(','), sys.argv[4].split(',')
STEPS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'game_steps.json')))
ACC = """(()=>{const A=window.__acc={t:[],cpu:[],iv:[],bad:[],seen:0};setInterval(()=>{const S=window.__swfPerf,now=performance.now();if(!S)return;
let f=A.seen;if(S.frames-f>S.cap)f=S.frames-S.cap;for(;f<S.frames;f++){const i=f%S.cap;A.t.push(now);A.cpu.push(S.cpu[i]);A.iv.push(S.iv[i]);A.bad.push(S.bad[i])}A.seen=S.frames},100)})()"""
q = lambda d, z: sorted(d)[min(len(d) - 1, int(z * len(d)))] if d else None
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(headless=False, args=['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'])
    for r in range(rounds):
        for g in games:
            for a in (arms if r % 2 == 0 else arms[::-1]):
                mv = g.endswith('+mouse'); folder = g.split('+')[0]; S = STEPS[folder]; k = 0; pg = b.new_page(viewport={'width': 1000, 'height': 1000}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
                pg.goto(f'http://localhost:8010/demo.html?test=wasm_probes/scangames/{a.split(":")[0]}/{folder}&perfhud=1' + "".join("&" + x for x in a.split(":")[1:]), wait_until="load", timeout=60000)
                if r == 0 and g == games[0] and a == arms[0]:
                    print('ADAPTER', pg.evaluate("async()=>{const a=await navigator.gpu.requestAdapter();return a?a.info.vendor+' / '+a.info.architecture:'none'}"), flush=True)
                pg.wait_for_selector('#btn-run:not([disabled])', timeout=120000); pg.click('#btn-run'); pg.evaluate(ACC); pg.bring_to_front()
                t0 = pg.evaluate('performance.now()'); start = time.time(); el = lambda: time.time() - start
                steps = [tuple(s) for s in S['steps']]; w0, w1 = S['window']; shots = S.get('shots', [w0, w1])
                pg.locator('#canvas').scroll_into_view_if_needed()
                while el() < w1 + .3:
                    if shots and shots[0] <= el():
                        t = shots[0]; shots = shots[1:]; pg.screenshot(path=os.path.join(out, f'{g}_{a.replace(":","_").replace("=","")}_r{r}_t{int(t):02d}.png'))
                    if steps and steps[0][0] <= el():
                        s, steps = steps[0], steps[1:]
                        if s[1] == 'click':
                            bx = pg.locator('#canvas').bounding_box(); pg.mouse.move(bx['x'] + bx['width'] * s[2], bx['y'] + bx['height'] * s[3]); pg.wait_for_timeout(120)
                            pg.mouse.down(); pg.wait_for_timeout(80); pg.mouse.up()
                        else: pg.keyboard.down(s[2]); pg.wait_for_timeout(s[3]); pg.keyboard.up(s[2])
                    if mv and el() > w0:   # the mouse goes round over the stage, one move each pass
                        k += 1; bx = pg.locator('#canvas').bounding_box(); pg.mouse.move(bx['x'] + bx['width'] * (.2 + .6 * (k * 7 % 100) / 100), bx['y'] + bx['height'] * (.2 + .6 * (k * 3 % 100) / 100)); pg.wait_for_timeout(4)
                    else: pg.wait_for_timeout(30)
                A = pg.evaluate('window.__acc'); pg.close()
                ix = [i for i, t in enumerate(A['t']) if w0 * 1000 <= t - t0 < w1 * 1000 and not A['bad'][i]]
                cpu = [A['cpu'][i] for i in ix]; iv = [A['iv'][i] for i in ix if A['iv'][i] > 0]; per = 1000 / S['fps']
                d = dict(n=len(ix), fps=len(ix) / (w1 - w0), p50=q(cpu, .5), p95=q(cpu, .95), mx=max(cpu or [0]), late=100 * sum(v > 1.5 * per for v in iv) / max(len(iv), 1), ivmax=max(iv or [0]), errors=errs[:3])
                res.setdefault((g, a), []).append(d); print(r, g, a, json.dumps({k: round(v, 2) if isinstance(v, float) else v for k, v in d.items()}), flush=True)
    b.close()
json.dump({f'{g} {a}': v for (g, a), v in res.items()}, open(os.path.join(out, 'games.json'), 'w'))
for (g, a), v in sorted(res.items()):
    m = lambda k: st.median(x[k] for x in v if x[k] is not None)
    print(f"{g:12s} {a:36s} cpu p50 {m('p50'):6.2f} p95 {m('p95'):6.2f} max {m('mx'):6.1f} ms | fps {m('fps'):6.2f} of {STEPS[g.split('+')[0]]['fps']} | late {m('late'):4.1f} % | longest gap {m('ivmax'):6.1f} ms")
