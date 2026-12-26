"""game_click.py <web dir> <out prefix> x,y[:wait] ... : run a game page, click at stage fractions, picture before and after each"""
import sys,functools,threading,http.server
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=sys.argv[1]));threading.Thread(target=sv.serve_forever,daemon=True).start()
A=['--enable-unsafe-webgpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--no-sandbox','--enable-features=Vulkan','--use-vulkan=swiftshader']
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path='/usr/bin/google-chrome',args=A); pg=b.new_page(viewport={'width':1000,'height':1000}); log=[]
    pg.on('console',lambda m:log.append(m.text[:150])); pg.on('pageerror',lambda e:log.append('PAGEERROR '+str(e)[:200]))
    pg.goto(f'http://127.0.0.1:{sv.server_address[1]}/index.html',wait_until='load'); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{const e=document.getElementById('btn-run'); if(e) e.click(); else if(window.runSwf) window.runSwf()}"); pg.wait_for_timeout(9000)
    x=pg.evaluate("()=>{const c=document.getElementById('canvas');c.scrollIntoView();const r=c.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}}"); print(x); shot=lambda f: pg.screenshot(path=f,clip=x,timeout=60000); shot(sys.argv[2]+'_0.png')
    for i,a in enumerate(sys.argv[3:],1):
        u,v=map(float,a.split(',')); X,Y=x['x']+x['width']*u,x['y']+x['height']*v
        pg.mouse.move(X,Y); pg.wait_for_timeout(500); pg.mouse.down(); pg.wait_for_timeout(300); pg.mouse.up(); pg.wait_for_timeout(3000); shot(f'{sys.argv[2]}_{i}.png')
    print([l for l in log if 'PAGEERROR' in l or 'abort' in l.lower()][:3]); b.close()
