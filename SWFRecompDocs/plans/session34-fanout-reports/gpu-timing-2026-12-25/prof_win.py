"""prof_win.py <out.json> <button_events mode>: CPU profile (CDP) of N while the mouse moves over a level; prints self and inclusive time by function."""
import json, sys, time, collections
from playwright.sync_api import sync_playwright
out, mode = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(headless=False, args=['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'])
    pg = b.new_page(viewport={'width': 1000, 'height': 1000})
    pg.goto(f'http://localhost:8010/demo.html?test=wasm_probes/scangames/s34prof/N&perfhud=1&edges=accurate&scene=0&blend=0&button_events={mode}', wait_until='load', timeout=60000)
    pg.wait_for_selector('#btn-run:not([disabled])', timeout=120000); pg.click('#btn-run'); pg.bring_to_front(); pg.locator('#canvas').scroll_into_view_if_needed()
    bx = lambda: pg.locator('#canvas').bounding_box()
    def click(x, y):
        q = bx(); pg.mouse.move(q['x'] + q['width'] * x, q['y'] + q['height'] * y); pg.wait_for_timeout(120); pg.mouse.down(); pg.wait_for_timeout(80); pg.mouse.up()
    pg.wait_for_timeout(4000); click(.871, .237); pg.wait_for_timeout(3000); click(.727, .167); pg.wait_for_timeout(9000); pg.keyboard.press('Space', delay=300); pg.wait_for_timeout(1500)
    c = pg.context.new_cdp_session(pg); c.send('Profiler.enable'); c.send('Profiler.setSamplingInterval', {'interval': 250}); f0 = pg.evaluate('window.__swfPerf.frames'); c.send('Profiler.start'); t = time.time(); k = 0; q = bx()
    while time.time() - t < 8:
        k += 1; pg.mouse.move(q['x'] + q['width'] * (.2 + .6 * (k * 7 % 100) / 100), q['y'] + q['height'] * (.2 + .6 * (k * 3 % 100) / 100)); pg.wait_for_timeout(4)
    P = c.send('Profiler.stop')['profile']; f1 = pg.evaluate('window.__swfPerf.frames'); pg.screenshot(path=out.replace('.json', '.png')); b.close()
N = {n['id']: n for n in P['nodes']}; par = {ch: n['id'] for n in P['nodes'] for ch in n.get('children', [])}
self_t = collections.Counter()
for s, d in zip(P['samples'], P['timeDeltas']): self_t[s] += d
S, I = collections.Counter(), collections.Counter()
for i, d in self_t.items():
    S[N[i]['callFrame']['functionName']] += d; seen = set(); j = i
    while j is not None:
        n = N[j]['callFrame']['functionName']
        if n not in seen: seen.add(n); I[n] += d
        j = par.get(j)
print('mode', mode, 'moves', k, 'frames', f1 - f0, 'ms profiled', sum(self_t.values()) / 1000)
print('SELF ms'); [print(f'{v/1000:9.1f} {n[:90]}') for n, v in S.most_common(28)]
print('INCLUSIVE ms'); [print(f'{v/1000:9.1f} {n[:90]}') for n, v in I.most_common(60)]
