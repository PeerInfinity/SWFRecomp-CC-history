import sys,re
def load(p):
    d={}
    for l in open(p,errors='replace'):
        l=l.rstrip('\n'); m=re.match(r'(.*?): (\S+=.*)$',l)
        if m:
            for kv in m[2].split():
                k,_,v=kv.partition('='); d[(m[1],k)]=v
        elif '=' in l:
            k,_,v=l.partition('='); d[('',k)]=v
    return d
a,b=load(sys.argv[1]),load(sys.argv[2])
miss=[k for k in a if k not in b or (b[k]=='undefined' and a[k]!='undefined')]
diff=[k for k in a if k in b and a[k]!=b[k] and k not in miss]; extra=[k for k in b if k not in a]
print(len(a),'members; missing',len(miss),'wrong',len(diff),'extra',len(extra))
if len(sys.argv)>3:
    from collections import Counter
    c=Counter(k[0] for k in miss); print(c.most_common(40)); print('wrong',diff[:30]); print('extra',extra[:30])
    if len(sys.argv)>4: print('missing',miss[:200])
