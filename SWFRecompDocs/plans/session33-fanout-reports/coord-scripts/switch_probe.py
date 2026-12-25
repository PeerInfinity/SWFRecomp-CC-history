"""Does the edge switch work on the gallery page? (headless, SwiftShader: function only, no timing)"""
import sys
from playwright.sync_api import sync_playwright
U='http://localhost:8010/demo.html?test=wasm_probes/scangames/%s/Snake'
Q="()=>({edges:window.Module&&Module.edges, sel:(document.querySelector('#swf-edges select')||{}).value||null, text:(document.getElementById('swf-edges')||{}).innerText, env:(typeof ENV!='undefined'?ENV.SWF_HIGH_SCAN:null), url:location.search})"
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path='/usr/bin/google-chrome',args=['--enable-unsafe-webgpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--no-sandbox','--enable-features=Vulkan','--use-vulkan=swiftshader'])
    c=b.new_context(viewport={'width':1000,'height':900}); pg=c.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    def ready():
        pg.wait_for_selector('#btn-run:not([disabled])',timeout=60000); pg.wait_for_timeout(500); return pg.evaluate(Q)
    pg.goto(U%'sw'); print('default ',ready())
   
    if pg.query_selector('#swf-edges select'):
        with pg.expect_navigation(): pg.select_option('#swf-edges select','fast')
        print('to fast ',ready());
        pg.reload(); print('reloaded',ready())
        pg.goto(U%'sw'+'&edges=accurate'); print('address ',ready())
    pg.goto(U%'nosw'); print('no switch',ready()); print('errors',errs); b.close()
