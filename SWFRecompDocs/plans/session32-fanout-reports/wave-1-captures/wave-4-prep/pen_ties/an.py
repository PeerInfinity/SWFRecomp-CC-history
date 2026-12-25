import sys,numpy as np; from PIL import Image
a=np.array(Image.open(sys.argv[1]).convert('L')).astype(int)<128
def best(cell,ref):
    r=[]
    for dy in (-1,0,1,2):
        for dx in (-1,0,1,2):
            r.append((int((np.roll(np.roll(ref,dy,0),dx,1)!=cell).sum()),dx,dy))
    return min(r)
names=['e.5','o.5','e.0','o.0','e.5/y.5','o.5/y.5','e.0/y.5','o.0/y.5','e.45','e.55']
for r,(px,y) in enumerate(((12,30),(24,80),(48,150),(12,230),(24,280),(48,350))):
    print(r,px,end=' ')
    ref=a[y-px-2:y+px//3+4,8:8+146]
    c2=a[y-px-2:y+px//3+4, 8+2*148:8+2*148+146]
    for c in range(10):
        x=8+c*148+(1 if c in(1,3,5,7) else 0)
        print(names[c],best(a[y-px-2:y+px//3+4,x:x+146],c2),end=' ')
    print()
