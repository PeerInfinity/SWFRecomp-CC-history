"""play_win.py <outdir> <plan.json> <page query> <mode,mode,...> [name]: play a page with each ?button_events= mode; one plan for all.
Plan: list of [action, ...]: wait s | click x y | qclick x y (move, press, release in one task, so between two frames) | qdrag x y x2 y2 (press, move, release in one task)
| move x y | key K ms | shot name. x, y are parts of the canvas."""
import json, os, sys
from playwright.sync_api import sync_playwright
out, plan, query, modes = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4].split(',')
name = sys.argv[5] if len(sys.argv) > 5 else 'play'
FIRE = """(l)=>{const c=document.getElementById('canvas'),r=c.getBoundingClientRect();for(const [t,x,y,b] of l)
c.dispatchEvent(new MouseEvent(t,{bubbles:true,cancelable:true,view:window,clientX:r.left+r.width*x,clientY:r.top+r.height*y,screenX:r.left+r.width*x,screenY:r.top+r.height*y,button:0,buttons:b}))}"""
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=False, args=['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'])
    for m in modes:
        pg = b.new_page(viewport={'width': 1000, 'height': 1000}); log = []
        pg.on('console', lambda e: log.append(e.text[:200])); pg.on('pageerror', lambda e: log.append('PAGEERROR ' + str(e)[:200]))
        pg.goto(f'http://localhost:8010/{query}&button_events={m}', wait_until='load', timeout=120000)
        pg.wait_for_selector('#btn-run:not([disabled])', timeout=180000); pg.click('#btn-run'); pg.bring_to_front(); pg.locator('#canvas').scroll_into_view_if_needed()
        at = lambda x, y: (lambda q: (q['x'] + q['width'] * x, q['y'] + q['height'] * y))(pg.locator('#canvas').bounding_box())
        for s in plan:
            a, v = s[0], s[1:]
            if a == 'wait': pg.wait_for_timeout(v[0] * 1000)
            elif a == 'move': pg.mouse.move(*at(*v))
            elif a == 'click': pg.mouse.move(*at(*v)); pg.wait_for_timeout(120); pg.mouse.down(); pg.wait_for_timeout(80); pg.mouse.up()
            elif a == 'qclick': pg.evaluate(FIRE, [['mousemove', *v, 0], ['mousedown', *v, 1], ['mouseup', *v, 0]])
            elif a == 'qdrag': pg.evaluate(FIRE, [['mousemove', v[0], v[1], 0], ['mousedown', v[0], v[1], 1], ['mousemove', v[2], v[3], 1], ['mouseup', v[2], v[3], 0]])
            elif a == 'key': pg.keyboard.down(v[0]); pg.wait_for_timeout(v[1]); pg.keyboard.up(v[0])
            elif a == 'shot': pg.locator('#canvas').screenshot(path=os.path.join(out, f'{name}_m{m}_{v[0]}.png'))
        print(name, 'mode', m, 'frames', pg.evaluate('window.__swfPerf?window.__swfPerf.frames:null'), 'errors', [l for l in log if 'rror' in l or 'abort' in l.lower()][:4], flush=True); pg.close()
    b.close()
