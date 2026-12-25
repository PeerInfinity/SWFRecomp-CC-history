# mdiff.py <png dir> <golden>: differing channels per cell of the 4 x 4 grid (columns = ratios), plus bounding boxes
import sys,glob
from PIL import Image
import numpy as np
for d,g in zip(sys.argv[1::2],sys.argv[2::2]):
    fs=[f for f in glob.glob(d+'/**/*.png',recursive=True) if 'actual' in f]
    a=np.asarray(Image.open(fs[0]).convert('RGB')).astype(int); b=np.asarray(Image.open(g).convert('RGB')).astype(int)
    e=np.abs(a-b); print(d.split('regression_')[-1],a.shape,b.shape,(e>0).sum())
    for r in range(4):
        for c in range(4):
            t=e[r*100:r*100+100,c*120:c*120+120]; m=t.max(2)
            if (m>0).any():
                y,x=np.nonzero(m); print(f'  r{r+1} c{c+1}: chan {(t>0).sum():6d} >2 {(t>2).sum():6d} max {t.max():3d} box x{x.min()}-{x.max()} y{y.min()}-{y.max()}')
