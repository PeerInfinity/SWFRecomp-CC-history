# moves.py <old_ref> <new_ref> <stem>: every status move, new and gone rows, totals
import json,subprocess,sys,collections
o,n,stem=sys.argv[1:4]
def rows(r): return json.loads(subprocess.run(['python3','tools/coord/allrows.py',r,stem],capture_output=True,text=True,check=True).stdout)
a,b=rows(o),rows(n)
print('old',len(a),dict(collections.Counter(a.values())));print('new',len(b),dict(collections.Counter(b.values())))
for k in sorted(set(a)|set(b)):
    if a.get(k)!=b.get(k): print(f'{str(a.get(k)):>16} -> {str(b.get(k)):<16} {k}')
