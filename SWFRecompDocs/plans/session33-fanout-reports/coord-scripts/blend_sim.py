import random,numpy as np
from PIL import Image
LEVELS=[0,1,2,63,64,127,128,129,200,254,255]; r=random.Random(33)
def level(): return r.choice(LEVELS) if r.random()<0.33 else r.randint(0,255)
def cols(o): return np.array([(level(),level(),level(),255 if o else max(1,level())) for _ in range(256)])
A,B,C=cols(True),cols(False),cols(False)
im=np.array(Image.open('ruffle-tests/tests/swfs/regression/blend_levels/output.expected.png').convert('RGB')).astype(int)
P={'shift':lambda c,a:c*(a+1)>>8,'round':lambda c,a:(c*a+127)//255,'trunc':lambda c,a:c*a//255}
def pm(X,f): a=X[:,3:4]; return f(X[:,:3],a),a
M=['multiply','screen','lighten','darken','difference','add','subtract','invert','overlay','hardlight']
def hard(s,sa,d,da,sel): return np.where(sel,2*s*d,sa*da-2*(da-d)*(sa-s)-1)
def mix(m,s,sa,d,da):
    if m=='add': return np.minimum(s+d,255),np.minimum(sa+da,255)
    if m=='subtract': return np.maximum(d-s,0),np.minimum(sa+da,255)
    t={'multiply':s*d,'screen':s*(da-d)+d*sa,'lighten':np.maximum(s*da,d*sa),'darken':np.minimum(s*da,d*sa),'difference':abs(s*da-d*sa),'invert':(da-d)*sa+(sa-s)*(255-da),'overlay':hard(s,sa,d,da,2*d<=da),'hardlight':hard(s,sa,d,da,2*s<=sa)}[m]
    return np.clip((s*(255-da)+d*(255-sa)+t)//255,0,255),sa+da*(255-sa)//255
yy=[i//16*4+2 for i in range(256)]; xx=[i%16*4+2 for i in range(256)]
if __name__=='__main__':
  for ps in P:
   for pd in P:
    out=[]
    for k,m in enumerate(M):
        s,sa=pm(C,P[ps]); d,da=pm(A,P[pd]); v,_=mix(m,s,sa,d,da); g=im[yy,[64*k+x for x in xx]]; u=int((v!=g).sum())
        d,da=pm(B,P[pd]); v,va=mix(m,s,sa,d,da); v=np.minimum(v+(255*(256-va)>>8),255); g=im[[64+y for y in yy],[64*k+x for x in xx]]; out.append((u,int((v!=g).sum())))
    print(ps,pd,out)
