import struct,zlib,sys
d=open(sys.argv[1],'rb').read(); b=zlib.decompress(d[8:]) if d[:3]==b'CWS' else d[8:]
n=b[0]>>3; p=(5+4*n+7)//8+4
class B:
    def __init__(s,x): s.x=x; s.p=0
    def u(s,n):
        v=0
        for _ in range(n): v=v<<1|(s.x[s.p>>3]>>(7-(s.p&7))&1); s.p+=1
        return v
    def s(s,n):
        v=s.u(n); return v-(1<<n) if n and v>>(n-1) else v
def glyph(x):
    r=B(x); f=r.u(4); l=r.u(4); X=Y=0; out=[]; f0=f1=0
    while True:
        if r.u(1)==0:
            fl=r.u(5)
            if fl==0: return out
            if fl&1: k=r.u(5); X=r.s(k); Y=r.s(k)
            if fl&2: f0=r.u(f)
            if fl&4: f1=r.u(f)
            if fl&8: r.u(l)
            out.append(('M',X,Y,f0,f1))
        elif r.u(1):
            k=r.u(4)+2
            if r.u(1): dx,dy=r.s(k),r.s(k)
            elif r.u(1): dx,dy=0,r.s(k)
            else: dx,dy=r.s(k),0
            X+=dx; Y+=dy; out.append(('L',X,Y))
        else:
            k=r.u(4)+2; c=(X+r.s(k),Y+r.s(k)); X,Y=c[0]+r.s(k),c[1]+r.s(k); out.append(('C',c,X,Y))
while True:
    h,=struct.unpack('<H',b[p:p+2]); p+=2; t=h>>6; L=h&63
    if L==63: L,=struct.unpack('<I',b[p:p+4]); p+=4
    if t==0: break
    if t in(48,75):
        q=b[p:p+L]; i=q[0]|q[1]<<8; fl=q[2]; nl=q[4]; o=5+nl; ng,=struct.unpack('<H',q[o:o+2]); o+=2; w=4 if fl&8 else 2
        off=[int.from_bytes(q[o+w*k:o+w*k+w],'little') for k in range(ng+1)]; codes=[struct.unpack('<H',q[o+off[ng]+2*k:o+off[ng]+2*k+2])[0] if fl&4 else q[o+off[ng]+k] for k in range(ng)]
        print('font',i,'tag',t,q[5:5+nl],'glyphs',ng,'flags',bin(fl))
        for ch in 'il!': 
            if ord(ch) in codes and len(sys.argv)>2: k=codes.index(ord(ch)); print('  ',ch,glyph(q[o+off[k]:]))
    p+=L
