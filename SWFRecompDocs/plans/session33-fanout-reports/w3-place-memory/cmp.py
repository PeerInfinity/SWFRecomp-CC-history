"""cmp.py A B : compares two leg directories by the run's text and pictures (times removed)"""
import sys,re,hashlib,json
from pathlib import Path
a,b=map(Path,sys.argv[1:3])
def norm(f):
    t=f.read_text(errors='replace'); t=re.sub(r'\[r=[^\]]*\]','',t); t=re.sub(r'(Results written to|exporting failures to) .*','',t); t=re.sub(r'/\S+','P',t); return re.sub(r'==\d+==|0x[0-9a-f]+','',t)
def pics(f):
    r={}   # pictures: the PNG lines of the text
    j=f.with_suffix('.json')
    if j.exists():
        for t in json.loads(j.read_text())['tests']:
            t=dict(t); [t.pop(k,None) for k in('phases','duration')]; r['json '+t['test']]=json.dumps(t,sort_keys=True)
    return r
A={f.name for f in a.glob('*.txt')}; B={f.name for f in b.glob('*.txt')}; n=d=0; bad=0
for x in sorted(A&B):
    n+=1
    if norm(a/x)!=norm(b/x) or pics(a/x)!=pics(b/x): d+=1; print('DIFF',x)
print(n,'compared,',d,'differ; only A',len(A-B),'only B',len(B-A), 'pass A',sum('PASS' in (a/x).read_text() for x in A&B))
