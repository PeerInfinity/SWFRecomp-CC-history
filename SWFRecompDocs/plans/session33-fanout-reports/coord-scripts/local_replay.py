import sys,json,re,difflib,time,os
from playwright.sync_api import sync_playwright
T,SW,SH,D=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; log=[]
import threading,functools,http.server
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def end_headers(s):
        s.send_header('Cross-Origin-Opener-Policy','same-origin'); s.send_header('Cross-Origin-Embedder-Policy','require-corp'); super().end_headers()
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D)); threading.Thread(target=sv.serve_forever,daemon=True).start(); U='http://localhost:%d/recompiler/'%sv.server_address[1]
A=["--enable-unsafe-webgpu","--ignore-gpu-blocklist","--no-sandbox","--enable-features=Vulkan,WebAssemblyJSPromiseIntegration","--use-vulkan=swiftshader"]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=A); pg=b.new_page(viewport={'width':1000,'height':1100})
    raw=[]; pg.on('console',lambda m:raw.append(m.text[:160])); pg.on('console',lambda m:log.append(m.text[7:] if m.text.startswith('[host] ') else '')); pg.on('pageerror',lambda e:log.append('PAGEERROR '+str(e)[:160]))
    t0=time.time(); pg.goto(U,wait_until='load',timeout=60000)
    pg.set_input_files('#fileInput',os.path.abspath(T+'/test.swf')); pg.wait_for_selector('#runBtn:not([disabled])',state='visible',timeout=120000); pg.click('#runBtn')
    while time.time()-t0<90 and not any('pushset true' in l for l in log): pg.wait_for_timeout(1000)
    print('status',pg.evaluate("document.getElementById('runStatus').innerText")[:300],raw[-8:]); print('started after',round(time.time()-t0)); pg.wait_for_timeout(9000)
    c=pg.locator('#canvas'); c.scroll_into_view_if_needed(); x=c.bounding_box(); print(x)
    for e in json.load(open(T+'/input.json')):
        if 'pos' in e: pg.mouse.move(x['x']+x['width']*e['pos'][0]/SW+.01,x['y']+x['height']*e['pos'][1]/SH+.01)
        if e['type']=='MouseDown': pg.mouse.down()
        elif e['type']=='MouseUp': pg.mouse.up()
        elif e['type']=='Wait': pg.wait_for_timeout(250)
    pg.wait_for_timeout(600); b.close()
k=re.compile(r'(move|down|up|  )').match
got=[l for m in log for l in m.splitlines() if k(l)]; want=[l for l in open(T+'/output.txt').read().splitlines() if k(l)]
d=list(difflib.unified_diff(want,got,lineterm='',n=0)); print('flash',len(want),'page',len(got),'EQUAL' if not d else '\n'.join(l[:110] for l in d[:30])); print([l for l in log if 'PAGEERROR' in l][:3])
open('/tmp/claude-1000/s/376031741925/scratchpad/local_got.txt','w').write('\n'.join(got))
