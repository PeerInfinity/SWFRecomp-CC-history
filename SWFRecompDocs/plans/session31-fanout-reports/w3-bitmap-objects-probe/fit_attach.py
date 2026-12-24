# AVM1 attachBitmap cells against the sampler of AVM2 Bitmap objects. Channels more than 2 off, one px margin; axis-aligned cells only.
import sys,numpy as np
from PIL import Image
sys.argv=['x','high','low']; src=open('../w3-local-oracles/minified-bitmap/magnify_and_objects/fit.py').read(); exec(src[:src.index('cells=[]')])
C=[]
for sm in (1,0):
    for i,(s,f) in enumerate(((100,0),(75,0),(50,0),(40,0),(20,0),(75,1),(40,1),(110,0))): C.append((10+i*66+.4*f,10+(1-sm)*80+.45*f,s/100,sm))
C+=[(10,170,1.5,1),(114,170,1.5,0),(218,170,3,1),(418,170,2,0)]
for q in ('high','low'):
    im=np.asarray(Image.open(f'attach.{q}.lnx.png').convert('RGB')).astype(int); print('==',q)
    for x,y,s,sm in C:
        w=64*s; X=np.arange(int(np.ceil(x))+1,min(550,int(x+w))-1); Y=np.arange(int(np.ceil(y))+1,int(y+w)-1)
        if s==3: X=X[X<416]
        t=im[Y][:,X]; r=[]
        for on,o in (('1px',(np.floor(x+.5),np.floor(y+.5))),('1/4',(np.round(x*4)/4,np.round(y*4)/4))):
            for l in range(4):
                for fn,f in (('nearest',near),('bilinear',bil)): r.append((int((np.abs(f(l,(X+.5-o[0])/s,(Y+.5-o[1])/s,False)-t)>2).sum()),f'{fn} L{l} {on}'))
        r.sort(key=lambda a:a[0]); print(f'x{s:<5} smooth={sm} frac={x%1>0} of {t.size:6d} | '+' | '.join(f'{a}: {b}' for a,b in r[:2]))
