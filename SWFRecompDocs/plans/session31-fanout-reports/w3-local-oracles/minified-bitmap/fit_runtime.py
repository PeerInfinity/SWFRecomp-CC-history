import numpy as np; from PIL import Image
import sys; P=sys.argv[1]
f=np.asarray(Image.open(P).convert('RGB')).astype(int)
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
cells=[('rect.4 +.45',64,64,.4,310.45,10.45,60),('33@.4',33,33,.4,10,110,45),('33@.2',33,33,.2,90,110,55),('50x30@.4',50,30,.4,180,110,40),('50x30@.2',50,30,.2,260,110,50),('256@.05',256,256,.05,10,210,45),('.6',64,64,.6,80,210,65),('.8',64,64,.8,180,210,65),('.95',64,64,.95,280,210,65),('n.3',64,64,.4,10.6,310.6,55),('n.2',64,64,.4,110.4,310.4,55),('n.25',64,64,.4,210.5,310.5,55),('n.45',64,64,.4,310.9,310.9,55)]
for n,w,h,s,X,Y,N in cells:
  b=bmp(w,h); res=[]
  for l in range(0,6):
    if (w|h)&((1<<l)-1) : continue
    m=mip(b,l)
    for mode in 'bn':
      for org in sorted({X,round(X),np.floor(X),np.floor(X*4+.5)/4}):
       for oy in sorted({Y,round(Y),np.floor(Y),np.floor(Y*4+.5)/4}):
        if (org-X)-(oy-Y)>1e-6 or (oy-Y)-(org-X)>1e-6: continue
        px=np.arange(int(X)+3,int(X)+N); py=np.arange(int(Y)+3,int(Y)+3+min(N-3,45))
        o=samp(m,(px+.5-org)/s/(1<<l),(py+.5-oy)/s/(1<<l),mode)
        d=abs(o-f[py[0]:py[-1]+1,px[0]:px[-1]+1]); res.append(((d.max(2)>1).mean(),d.mean(),'L%d %s org %.2f'%(l,mode,org)))
  res.sort(); print(n,*['%s bad %.3f mean %.2f;'%(r[2],r[0],r[1]) for r in res[:3]])
