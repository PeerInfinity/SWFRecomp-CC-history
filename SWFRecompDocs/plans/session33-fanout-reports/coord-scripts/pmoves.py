# pmoves.py <old> <new>: every single picture comparison (suite/test/comparison)
import json,subprocess,sys,collections
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
def load(r):
    return {(e['suite'],e['test'],e['comparison']):(e['status'],e.get('outliers')) for f in g('ls-tree','-r','--name-only',r).split('\n') if f.endswith('/image_results_graphics.json') for e in json.loads(g('show',f'{r}:{f}'))['results']}
a,b=load(sys.argv[1]),load(sys.argv[2]); C=collections.Counter
print(len(a),dict(C(v[0] for v in a.values())),len(b),dict(C(v[0] for v in b.values())))
for k in sorted(set(a)|set(b)):
    if a.get(k)!=b.get(k): print('STATUS' if (a.get(k) or [0])[0]!=(b.get(k) or [0])[0] else '      ','/'.join(k),a.get(k),'->',b.get(k))
