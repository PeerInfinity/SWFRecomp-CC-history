# s3d.py: load each page in Chrome (SwiftShader Vulkan), run it, print the console and save screenshots
import sys, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright
root=sys.argv[1]; H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)
H.log_message=lambda *a:None
srv=socketserver.TCPServer(('127.0.0.1',8491),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path="/usr/bin/google-chrome",args=["--enable-unsafe-webgpu","--ignore-gpu-blocklist","--enable-unsafe-swiftshader","--use-angle=swiftshader","--no-sandbox","--enable-features=Vulkan","--use-vulkan=swiftshader"])
    for n in sys.argv[2:]:
        pg=b.new_page(); log=[]
        pg.on('console',lambda m:log.append(m.text)); pg.on('pageerror',lambda e:log.append('PAGEERROR '+str(e)))
        pg.goto(f'http://127.0.0.1:8491/{n}/index.html'); pg.wait_for_function("!document.getElementById('btn-run').disabled",timeout=60000)
        pg.click('#btn-run')
        t=__import__('time').time()
        for i in range(4):
            pg.wait_for_timeout(2500); pg.query_selector('#canvas').screenshot(path=f'{root}/{n}.{i}.png')
        print('==',n,len(log),'frames',pg.evaluate('window.__swfPerf && window.__swfPerf.frames'),'secs',round(__import__('time').time()-t,1)); print('\n'.join(l[:200] for l in log if not l.startswith('[render] ') and not l.startswith('[HEAP]'))[:2500])
        pg.close()
    b.close()
