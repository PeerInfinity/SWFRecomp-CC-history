"""rows.py CANARY_DIR LABEL_A LABEL_B: px off the golden in two canary captures, rows where B is worse"""
import sys,glob,os,pathlib,numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[4]
from PIL import Image
S=f'{ROOT}/ruffle-tests/tests/swfs/'; C,a,b=sys.argv[1:4]; out=[]
L=lambda p:np.array(Image.open(p).convert('RGB')).astype(int)
for p in sorted(glob.glob(f'{C}/{a}/**/*.png',recursive=True)):
    r=os.path.relpath(p,f'{C}/{a}'); q=f'{C}/{b}/{r}'; g=S+r[:-4]+'.expected.png'
    if not(os.path.exists(q) and os.path.exists(g)): continue
    A,B,G=L(p),L(q),L(g)
    if not A.shape==B.shape==G.shape: continue
    f=lambda X:(int((np.abs(X-G).max(2)>1).sum()),int((np.abs(X-G).max(2)>3).sum()),int(np.abs(X-G).max()))
    out.append((r,f(A),f(B),int((np.abs(A-B).max(2)>3).sum())))
print(len(out),'pictures with a golden;',sum(o[2][1]>o[1][1] for o in out),'have more px >3 off in',b)
for o in sorted(out,key=lambda o:o[1][1]-o[2][1])[:45]:
    if o[2][1]>o[1][1]: print(o)
