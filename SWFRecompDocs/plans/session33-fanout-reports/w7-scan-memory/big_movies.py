"""big_movies.py OUT_DIR: over.swf (frame 3 needs more than 2,097,152 vertices), grown.swf (grown by frame 3, then one tile moves)"""
import sys, pathlib, struct
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'ruffle-tests/tests/swfs/regression/scan_vertices_grow'))
import create_test_swf as c
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
sh=c.shape; c.shape=lambda a,b,rgb: sh(a,b,[min(255,max(0,v)) for v in rgb])
c.COMBS=(175,1400); b=c.movie(False)[0]
(out/'over.swf').write_bytes(b)
c.COMBS=(175,250); b=c.movie(False)[0]
p=8+(5+4*(b[8]>>3)+7)//8; q=p+4; n=0
while n<3:
    h,=struct.unpack_from('<H',b,q); l=h&63; k=2
    if l==63: l,=struct.unpack_from('<I',b,q+2); k=6
    n+=(h>>6)==1; q+=k+l
sf=c.show_frame(); body=b[8:p]+struct.pack('<HH',30<<8,3)+b[p+4:q-len(sf)]+c.do_action(b'\x07')+sf+c.end_tag()
# grown, going on: 16 frames, the last tile moves by a px in each frame after 3
last=0; q=p+4
import struct as S
while True:
    h,=S.unpack_from('<H',b,q); l=h&63; k=2
    if l==63: l,=S.unpack_from('<I',b,q+2); k=6
    if h>>6==26: last=S.unpack_from('<H',b,q+k+1)[0]
    if h>>6==1:
        n3=globals().get('n3',0)+1
        if n3==3: q+=k+l; break
    q+=k+l
def mv(i):
    x=20*i; nb=c.need(x,0); return c.tag(26,b'\x05'+S.pack('<H',last)+c.Bits().u(0,2).u(nb,5).s(x,nb).s(0,nb).bytes())
body=b[8:p]+S.pack('<HH',30<<8,20)+b[p+4:q]+b''.join(mv(i)+c.show_frame() for i in range(1,18))+c.end_tag()
(out/'grown.swf').write_bytes(b'FWS\x08'+struct.pack('<I',8+len(body))+body)
