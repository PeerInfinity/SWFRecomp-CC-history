"""sum.py DIR : each kind of AddressSanitizer report with the first frames of our code, and its rows"""
import sys,re
from pathlib import Path
from collections import defaultdict
d=defaultdict(set); rc=defaultdict(list)
for f in sorted(Path(sys.argv[1]).glob('*.err')):
    t=f.read_text(errors='replace'); k=f.name[:-4]; rc[t.split('\n')[0]].append(k)
    for b in re.split(r'(?m)^=+$|^==\d+==ERROR',t)[1:]:
        m=re.search(r'AddressSanitizer: (\S+)',b)
        if not m: continue
        fr=re.findall(r'#\d+ \S+ in (\S+) (\S+)',b)
        fr=[(a,s.split('/')[-1]) for a,s in fr][:4]
        d[m[1]+' '+' < '.join(f'{a}@{s}' for a,s in fr)].add(k)
print({k:len(v) for k,v in rc.items()}); [print(k,v[:20]) for k,v in rc.items() if k!='rc=0']
for k,v in sorted(d.items(),key=lambda x:-len(x[1])): print(len(v),k,'|',' '.join(sorted(v)[:6]))
