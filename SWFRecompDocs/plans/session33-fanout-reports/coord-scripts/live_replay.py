import sys,json,re,difflib,time,os
from playwright.sync_api import sync_playwright
T,SW,SH=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); log=[]
A=["--enable-unsafe-webgpu","--ignore-gpu-blocklist","--no-sandbox","--enable-features=Vulkan,WebAssemblyJSPromiseIntegration","--use-vulkan=swiftshader"]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=A); pg=b.new_page(viewport={'width':1000,'height':1100})
    pg.on('console',lambda m:log.append(m.text[7:] if m.text.startswith('[host] ') else '')); pg.on('pageerror',lambda e:log.append('PAGEERROR '+str(e)[:160]))
    t0=time.time(); pg.goto('https://peerinfinity.github.io/SWFRecomp-CC/recompiler/',wait_until='load',timeout=60000)
    pg.set_input_files('#fileInput',os.path.abspath(T+'/test.swf')); pg.wait_for_selector('#runBtn:not([disabled])',state='visible',timeout=120000); pg.click('#runBtn')
    while time.time()-t0<400 and not any('pushset true' in l for l in log): pg.wait_for_timeout(1000)
    print('started after',round(time.time()-t0)); pg.wait_for_timeout(9000)
    c=pg.locator('#canvas'); c.scroll_into_view_if_needed(); x=pg.evaluate("()=>{const c=document.getElementById('canvas');const r=c.getBoundingClientRect();return {x:r.x+c.clientLeft,y:r.y+c.clientTop,width:c.clientWidth,height:c.clientHeight}}"); print(x)
    for e in json.load(open(T+'/input.json')):
        if 'pos' in e: pg.mouse.move(x['x']+x['width']*e['pos'][0]/SW+.01,x['y']+x['height']*e['pos'][1]/SH+.01)
        if e['type']=='MouseDown': pg.mouse.down()
        elif e['type']=='MouseUp': pg.mouse.up()
        elif e['type']=='Wait': pg.wait_for_timeout(250)
    pg.wait_for_timeout(600); b.close()
k=re.compile(r'(move|down|up|  )').match
got=[l for m in log for l in m.splitlines() if k(l)]; want=[l for l in open(T+'/output.txt').read().splitlines() if k(l)]
d=list(difflib.unified_diff(want,got,lineterm='',n=0)); print('flash',len(want),'page',len(got),'EQUAL' if not d else '\n'.join(l[:110] for l in d[:30])); print([l for l in log if 'PAGEERROR' in l][:3])
open('/tmp/claude-1000/s/376031741925/scratchpad/live_got.txt','w').write('\n'.join(got))
