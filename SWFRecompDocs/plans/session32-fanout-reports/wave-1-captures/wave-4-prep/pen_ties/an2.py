import numpy as np,sys; from PIL import Image
a=np.array(Image.open(sys.argv[1]).convert('L')).astype(int)<128
# letters of row 3..5: compare each letter's columns' centre of mass with same letter in cell e.0
from itertools import groupby
def runs(cell):
    c=cell.any(0); out=[];x=0
    for k,g in groupby(c):
        n=len(list(g)); 
        if k: out.append((x,x+n))
        x+=n
    return out
for r,(px,y) in enumerate(((12,30),(24,80),(48,150),(12,230),(24,280),(48,350))):
    for c in (0,1,2,3):
        x=8+c*148
        print(r,px,c,runs(a[y-px-2:y+px//3+4,x:x+146]))
