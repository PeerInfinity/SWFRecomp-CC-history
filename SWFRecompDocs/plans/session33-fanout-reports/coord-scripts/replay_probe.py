"""replay_probe.py <web dir> <test dir> <stage w> <stage h>: play input.json with real mouse events, compare the trace with output.txt"""
import sys,json,functools,threading,http.server,difflib
from playwright.sync_api import sync_playwright
D,T,SW,SH=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
ev=json.load(open(T+'/input.json')); want=open(T+'/output.txt').read().splitlines()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path='/usr/bin/google-chrome',args=['--enable-unsafe-webgpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--no-sandbox','--enable-features=Vulkan','--use-vulkan=swiftshader'])
    pg=b.new_page(viewport={'width':900,'height':900}); log=[]
    pg.on('console',lambda m:log.append(m.text)); pg.on('pageerror',lambda e:log.append('PAGEERROR '+str(e)[:300]))
    pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html',wait_until='load'); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{const e=document.getElementById('btn-run'); if(e) e.click(); else window.runSwf()}"); pg.wait_for_timeout(9000)
    c=pg.locator('#canvas'); c.scroll_into_view_if_needed(); x=c.bounding_box(); print('canvas',x['width'],x['height'],'events',len(ev))
    for e in ev:
        if 'pos' in e: pg.mouse.move(x['x']+x['width']*e['pos'][0]/SW+.01,x['y']+x['height']*e['pos'][1]/SH+.01)
        if e['type']=='MouseDown': pg.mouse.down()
        elif e['type']=='MouseUp': pg.mouse.up()
        elif e['type']=='Wait': pg.wait_for_timeout(220)
    pg.wait_for_timeout(500); b.close()
bad=[l for l in log if 'PAGEERROR' in l or 'abort' in l.lower()]
import re; got=[l for m in log for l in m.splitlines() if re.match(r'(move|down|up|  |PAGEERROR)',l)]; want=[l for l in want if re.match(r'(move|down|up|  )',l)]
d=[l for l in difflib.unified_diff(want,got,'flash','browser',lineterm='',n=0) if not l.startswith('@@')]
print('want',len(want),'got',len(got),'minus',sum(l[0]=='-' for l in d)-1,'plus',sum(l[0]=='+' for l in d)-1,'errors',bad[:3]); print('\n'.join(l[:120] for l in d[:60]))

