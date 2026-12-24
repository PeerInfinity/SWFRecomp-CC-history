"""channels off (tolerance of the test) among: golden, FP32 Windows, FP32 Linux, both LOW. usage: compare.py <repo root>"""
import sys,os,glob
import numpy as np
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); S=sys.argv[1]+'/ruffle-tests/tests/swfs/'
L=lambda f:np.array(Image.open(f).convert('RGB')).astype(int)
def n(a,b): return 'size' if a.shape!=b.shape else '%d/%d'%((np.abs(a-b)>0).sum(),(np.abs(a-b)>2).sum())
print('%-52s %14s %14s %14s   (channels off by >0 / >2)'%('row','win-lnx','golden-lnx','golden-win'))
for f in sorted(glob.glob(D+'/*.lnx.png')):
    t=os.path.basename(f)[:-8]; b=t.replace('.screen',''); w=D+'/'+b+'.win.png'; g=S+b.replace('__','/')+'/output.expected.png'; g=g+'.upstream' if os.path.exists(g+'.upstream') and '--upstream' in sys.argv else g
    l=L(f); print('%-52s %14s %14s %14s'%(t,n(L(w),l) if os.path.exists(w) else '-',n(L(g),l),n(L(g),L(w)) if os.path.exists(w) else '-'))
