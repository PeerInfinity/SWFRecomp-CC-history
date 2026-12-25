import sys,subprocess,bisect
exe,f=sys.argv[1:3]
syms=[]
for l in subprocess.run(['nm','-n','--defined-only',exe],capture_output=True,text=True).stdout.splitlines():
    a,k,n=l.split(' ',2)
    if k in 'bBdD': syms.append((int(a,16),n))
ad=[s[0] for s in syms]
lines=open(f).read().split('\n'); pcs=[]
for l in lines:
    if l.startswith('H'): pcs+=l.split()[2:6]
m={}
if pcs:
    u=sorted(set(pcs)); u=[x for x in u if int(x,16)<1<<40]
    r=subprocess.run(['addr2line','-f','-s','-e',exe]+u,capture_output=True,text=True).stdout.split('\n')
    m={x:r[2*i] for i,x in enumerate(u)}
K=['clip','list','entry']; out=set()
for l in lines:
    p=l.split()
    if l.startswith('S'):
        a=int(p[2],16); i=bisect.bisect_right(ad,a)-1; out.add(f'{K[int(p[1])]} <- static {syms[i][1]}+{a-syms[i][0]}')
    elif l.startswith('H'): out.add(f'{K[int(p[1])]} <- heap {" < ".join(m.get(x,"?") for x in p[2:6])} {p[6]} {" ".join(p[7:])}')
for o in sorted(out): print(o)
