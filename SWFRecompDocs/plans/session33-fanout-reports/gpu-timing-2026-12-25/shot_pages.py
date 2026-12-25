"""shot_pages.py <outdir> <page>...: run each page 5 s on the real GPU and save a screenshot of the page (never the desktop)."""
import sys, os
from playwright.sync_api import sync_playwright
out = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(headless=False, args=['--enable-unsafe-webgpu', '--ignore-gpu-blocklist'])
    for n in sys.argv[2:]:
        pg = b.new_page(viewport={'width': 900, 'height': 760}); log = []
        pg.on('console', lambda m: log.append(m.text[:160])); pg.on('pageerror', lambda e: log.append('PAGEERROR ' + str(e)[:160]))
        pg.goto('http://localhost:8010/' + n, wait_until='load')
        pg.wait_for_function("(document.getElementById('btn-run')&&!document.getElementById('btn-run').disabled)||(window.Module&&Module.calledRun)", timeout=120000)
        pg.evaluate("()=>{const e=document.getElementById('btn-run'); if(e) e.click(); else window.runSwf()}")
        pg.wait_for_timeout(5000)
        pg.screenshot(path=os.path.join(out, n.split('/')[2] + '.png')); print(n, 'errors', [l for l in log if 'rror' in l][:3], flush=True); pg.close()
    b.close()
