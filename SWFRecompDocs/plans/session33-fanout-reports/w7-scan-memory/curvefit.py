# red-on-white circle of column 1, row 1: golden coverage per px in 16ths against variants of lqs_bent_fixed
import numpy as np, itertools, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
from PIL import Image
G=np.array(Image.open(ROOT/'ruffle-tests/tests/swfs/regression/avm1_mask_edges_high/output.expected.png').convert('RGB')).astype(int)
gold=np.rint((255-G[21:77,121:177,1])/16).astype(int)
fl=math.floor; tr=math.trunc; rn=lambda v:fl(v+.5); cl=math.ceil
arcs=[((596,86),(706,86),(706,196),1),((706,196),(706,306),(596,306),1),((486,196),(486,306),(596,306),-1),((596,86),(486,86),(486,196),-1)]
def run(bits,fdt,fa,fs,pbits,half,vfirst):
    P=1<<pbits; L=[[None]*2 for _ in range(400)]
    for (x0,y0),(cx,cy),(ex,ey),w in arcs:
        by=ey-y0; dt=fdt((1<<bits)/(2*by))/(1<<bits)
        vx=2*(cx-x0)*P; vy=2*(cy-y0)*P
        ax=fa(2*(ex-2*cx+x0)*P*dt); ay=fa(2*(ey-2*cy+y0)*P*dt)
        xb,yb,i=x0*P,y0*P,0; n=2*by+2
        for r in range(y0,ey):
            while yb<r*P and i<n:
                if vfirst: vx+=ax; vy+=ay
                xb+=fs(vx*dt); yb+=fs(vy*dt)
                if not vfirst: vx+=ax; vy+=ay
                i+=1
            L[r][0 if w<0 else 1]=fl(xb/P+.5) if half=='up' else cl(xb/P-.5) if half=='down' else round(xb/P)
    c=np.zeros((56,56),int)
    for r in range(84,308):
        a,b=L[r]
        if a is None or b is None: continue
        for x in range(a,b): c[r//4-21,x//4-121]+=1
    return (c!=gold).sum(), int((c-gold).sum())
res=[]
F={'floor':fl,'trunc':tr,'round':rn,'ceil':cl}
for bits in (16,20,24,30):
  for d,a,s in itertools.product(F,F,F):
    for pb in (8,12,16,20):
      for h in ('up','down','even'):
        res.append((run(bits,F[d],F[a],F[s],pb,h,0),bits,d,a,s,pb,h))
res.sort(key=lambda t:(t[0][0],abs(t[0][1])))
print('now',[r for r in res if r[1:]==(30,'floor','floor','floor',16,'up')])
for r in res[:14]: print(r)
