import numpy as np; from PIL import Image


def bmp(w,h):
  y,x=np.mgrid[0:h,0:w]; return np.stack([(x*37+y*11)&255,(x*5+y*61)&255,((x^y)*29)&255],2)
def mip(b,l):
  for _ in range(l): b=(b[::2,::2]+b[1::2,::2]+b[::2,1::2]+b[1::2,1::2])//4
  return b
def samp(b,tx,ty,mode):
  h,w,_=b.shape
  if mode=='n':
    return b[np.floor(ty-1e-3).astype(int)%h][:,np.floor(tx-1e-3).astype(int)%w].astype(float)
  u=tx-.5;v=ty-.5;u0=np.floor(u).astype(int);v0=np.floor(v).astype(int);fu=(u-u0)[None,:,None];fv=(v-v0)[:,None,None]
  g=lambda j,i:b[j%h][:,i%w]
  return np.floor((g(v0,u0)*(1-fu)+g(v0,u0+1)*fu)*(1-fv)+(g(v0+1,u0)*(1-fu)+g(v0+1,u0+1)*fu)*fv+.01)
import sys
for p in sys.argv[1:]:
  f=np.asarray(Image.open(p).convert('RGB')).astype(int); print(p)
  for r,(s,o) in enumerate(((.4,0),(.4,.45),(.6,0),(.2,0))):
    for c,nm in enumerate(('40 fill','40 place','42 fill','42 place')):
      X=10+c*100+o;Y=10+r*95+o;b=bmp(64,64);res=[]
      px=np.arange(int(X)+4,int(X)+70);py=np.arange(int(Y)+4,int(Y)+70)
      for l in range(4):
        m=mip(b,l)
        for mode in 'bn':
          for q in ({0} if not o else {0,-.45,.05,-.2,.55}):
            O=samp(m,(px+.5-X-q)/s/(1<<l),(py+.5-Y-q)/s/(1<<l),mode);d=abs(O-f[py[0]:py[-1]+1,px[0]:px[-1]+1]);res.append(((d.max(2)>1).mean(),d.mean(),'L%d%s%+.2f'%(l,mode,q)))
      res.sort(); print('  %.1f+%.2f %-9s'%(s,o,nm),*['%s %.3f/%.2f'%(a[2],a[0],a[1]) for a in res[:2]])
