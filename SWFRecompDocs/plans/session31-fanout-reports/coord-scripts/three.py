import json,glob,io,subprocess,sys,os,tomllib
import numpy as np; from PIL import Image
W,B=sys.argv[1:]
def L(b): return np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(int)
print('%-52s %4s %-6s %9s %9s %9s | L1 ours-FP / ours-G / FP-G'%('test:cmp','tol','FPpass','ours>G','FP>G','ours>FP'))
for f in sorted(glob.glob(W+'/fp/*.json')):
    d=json.load(open(f)); t=d['test']
    for c,v in d['comparisons'].items():
        fp=W+'/fp/png/'+t.replace('/','__')+'__'+c+'.png'
        r=subprocess.run(['git','show',f'{B}:images/{t}/{c}.actual.png'],capture_output=True)
        if r.returncode: continue
        g=None
        for n in (c+'.expected.png',c+'.png'):
            p=f'ruffle-tests/tests/swfs/{t}/{n}'
            if os.path.exists(p): g=L(open(p,'rb').read())
        if not os.path.exists(fp): print(t,c,'nofp',v); continue
        o=L(r.stdout); q=L(open(fp,'rb').read())
        if g is None or not(o.shape==q.shape==g.shape): print(t,c,'shape',o.shape,q.shape,None if g is None else g.shape); continue
        tol=(v.get('checks') or [{}])[0].get('tolerance',0); k=lambda a,b:int((abs(a-b)>tol).sum())
        print('%-52s %4d %-6s %9d %9d %9d | %d / %d / %d'%(t.replace('from_shumway','sh').replace('from_gnash/misc-ming.all','gn')+':'+c,tol,'EXACT' if v.get('exact') else v.get('pass'),k(o,g),k(q,g),k(o,q),abs(o-q).sum(),abs(o-g).sum(),abs(q-g).sum()))
