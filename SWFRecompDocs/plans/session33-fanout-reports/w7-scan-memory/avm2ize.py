"""avm2ize.py IN.swf OUT.swf: a script-free timeline movie as an AVM2 one (empty document class)."""
import sys,struct,pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'ruffle-tests/tests/swfs/regression/_lib'))
from abcasm import Movie
from avm1asm import tag
b=open(sys.argv[1],'rb').read(); n=b[8]>>3; p=8+(5+4*n+7)//8+4
m=Movie(version=15,base='flash.display.MovieClip')
abc=tag(82,struct.pack('<I',1)+b'\0'+m.abc()); sym=tag(76,struct.pack('<HH',1,0)+m.name.encode()+b'\0')
body=b[8:p]+tag(69,struct.pack('<I',8))
rest=b[p:]; i=0
while True:
    h,=struct.unpack_from('<H',rest,i); l=h&63; k=2
    if l==63: l,=struct.unpack_from('<I',rest,i+2); k=6
    if h>>6==1: break
    i+=k+l
body+=rest[:i]+abc+sym+rest[i:]
open(sys.argv[2],'wb').write(b'FWS'+bytes([15])+struct.pack('<I',8+len(body))+body)
