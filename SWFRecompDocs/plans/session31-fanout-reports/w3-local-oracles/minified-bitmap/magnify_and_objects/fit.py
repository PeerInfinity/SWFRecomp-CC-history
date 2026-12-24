# Which sampler explains each cell? Outlier channels (tolerance 2) inside the cell, one px margin.
import numpy as np, sys
from PIL import Image
B=np.zeros((64,64,3),int)
for y in range(64):
    for x in range(64): B[y,x]=[(x*37+y*11)&255,((x*5)^(y*91))&255,(x*y*7)&255]
def mips(b):
    L=[b]
    while len(L[-1])>1: a=L[-1]; L.append((a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])//4)
    return L
M=mips(B)
def near(l,u,v,rep):
    b=M[l]; n=len(b); i=np.floor(u/2**l+1e-6).astype(int); j=np.floor(v/2**l+1e-6).astype(int)
    f=(lambda k:k%n) if rep else (lambda k:np.clip(k,0,n-1)); return b[f(j)][:,f(i)]
def bil(l,u,v,rep):
    b=M[l]; n=len(b); p=u/2**l-.5; q=v/2**l-.5; i=np.floor(p).astype(int); j=np.floor(q).astype(int); fx=(p-i)[None,:,None]; fy=(q-j)[:,None,None]
    f=(lambda k:k%n) if rep else (lambda k:np.clip(k,0,n-1))
    g=lambda J,I:b[f(J)][:,f(I)]
    return np.floor((g(j,i)*(1-fx)+g(j,i+1)*fx)*(1-fy)+(g(j+1,i)*(1-fx)+g(j+1,i+1)*fx)*fy+.01)
cells=[]
for r in range(2):
    for i,s in enumerate([1.5,3,8,1.25]): cells.append((f'fill x{s} smooth={r==0}'+(' frac' if i==3 else ''),10+i*130+(.4 if i==3 else 0),10+r*110+(.45 if i==3 else 0),s,100,90,True))
for r in range(2):
    for i,s in enumerate([1,.75,.5,.4,.2,.75,.4,1.1]): cells.append((f'Bitmap x{s} smooth={r==0}'+(' frac' if i in(5,6) else ''),10+i*66+(.4 if i in(5,6) else 0),235+r*80+(.45 if i in(5,6) else 0),s,64*s,64*s,False))
for q in ('high','low'):
    im=np.asarray(Image.open(q+'.lnx.png').convert('RGB')).astype(int); print('==',q)
    for n,x,y,s,w,h,rep in cells:
        X=np.arange(int(np.ceil(x))+1,int(x+w)-1); Y=np.arange(int(np.ceil(y))+1,int(y+h)-1); t=im[Y][:,X]; res=[]
        for on,o in (('raw',(x,y)),('1px',(np.floor(x+.5),np.floor(y+.5))),('1/4',(np.round(x*4)/4,np.round(y*4)/4))):
            for l in range(0,4):
                for fn,f in (('nearest',near),('bilinear',bil)):
                    d=np.abs(f(l,(X+.5-o[0])/s,(Y+.5-o[1])/s,rep)-t); res.append((int((d>2).sum()),f'{fn} L{l} origin {on}'))
        res.sort(key=lambda a:a[0]); print(f'{n:30s} {t.size:6d} ch | '+' | '.join(f'{a}: {b}' for a,b in res[:3]))
