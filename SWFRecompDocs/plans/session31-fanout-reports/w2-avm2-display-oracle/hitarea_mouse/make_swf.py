"""Writes the hitArea mouse probe (no AS3 compiler needed): make_swf.py out.swf

a (0,0 20x20, child c at 40,0) has hitArea = h (100,0, invisible); plain is at 0,60.
The root traces e.target.name on mouseDown.
"""
import struct,sys
def u(n):
    o=b''
    while n>127: o+=bytes([n&127|128]); n>>=7
    return o+bytes([n])
strs=['']; mns=[]; ints=[0]
def st(s):
    if s not in strs: strs.append(s)
    return strs.index(s)
def mn(s,ns=1):
    k=(ns,st(s))
    if k not in mns: mns.append(k)
    return mns.index(k)+1
def i(n): return b'\x25'+u(n)            # pushshort
G0=b'\xd0'
def get(n): return b'\x66'+u(mn(*n) if isinstance(n,tuple) else mn(n))
def callv(n,c): return b'\x4f'+u(mn(n))+u(c)
def setp(n): return b'\x61'+u(mn(n))
def new(n,ns=2): return b'\x5d'+u(mn(n,ns))+b'\x4a'+u(mn(n,ns))+b'\x00'
def s(x): return b'\x2c'+u(st(x))
nsnames=['','flash.display','flash.events']
def lset(r): return b'\x63'+bytes([r])
def L(r): return b'\x62'+bytes([r])
def sprite(r,name,x,y):
    return new('Sprite')+lset(r)+L(r)+s(name)+setp('name')+L(r)+get('graphics')+i(255)+callv('beginFill',1)+\
      L(r)+get('graphics')+i(x)+i(y)+i(20)+i(20)+callv('drawRect',4)
ctor=G0+b'\x30'+G0+b'\x49\x00'+sprite(1,'a',0,0)+sprite(2,'h',100,0)+sprite(3,'c',40,0)+\
  L(1)+L(3)+callv('addChild',1)+G0+L(1)+callv('addChild',1)+G0+L(2)+callv('addChild',1)+\
  L(2)+b'\x27'+setp('visible')+L(1)+L(2)+setp('hitArea')+\
  sprite(4,'plain',0,60)+G0+L(4)+callv('addChild',1)+\
  G0+s('mouseDown')+G0+get('down')+callv('addEventListener',2)+\
  b'\x5d'+u(mn('trace'))+s('ready')+callv('trace',1)+b'\x47'
down=G0+b'\x30'+b'\x5d'+u(mn('trace'))+b'\xd1'+get('target')+get('name')+callv('trace',1)+b'\x47'
objm=mn('Object'); test=mn('Test'); spr=mn('Sprite',2); dn=mn('down')
chain=[('Object',1),('EventDispatcher',3),('DisplayObject',2),('InteractiveObject',2),('DisplayObjectContainer',2),('Sprite',2)]
init=G0+b'\x30'+b'\x65\x00'
for c in chain: init+=b'\x60'+u(mn(*c))+b'\x30'
init+=b'\x60'+u(spr)+b'\x58\x00'+b'\x1d'*6+b'\x68'+u(test)+b'\x47'
nsi=[st(n) for n in nsnames]
abc=struct.pack('<HH',16,46)+u(0)+u(0)+u(0)
abc+=u(len(strs))+b''.join(u(len(x))+x.encode() for x in strs[1:])
abc+=u(len(nsi)+1)+b''.join(b'\x16'+u(n) for n in nsi)+u(0)
abc+=u(len(mns)+1)+b''.join(b'\x07'+u(a)+u(b) for a,b in mns)
abc+=u(4)+b'\0\0\0\0'*1+u(1)+u(0)+u(0)+u(0)+u(0)+b'\0\0\0\0'*2   # ctor, down(1 arg), init, cinit
abc+=u(0)
abc+=u(1)+u(test)+u(spr)+b'\x00'+u(0)+u(0)+u(1)+u(dn)+b'\x01'+u(0)+u(1)
abc+=u(3)+u(0)
abc+=u(1)+u(2)+u(1)+u(test)+b'\x04'+u(1)+u(0)
def body(m,ms,lc,ins,mx,c): return u(m)+u(ms)+u(lc)+u(ins)+u(mx)+u(len(c))+c+u(0)+u(0)
abc+=u(4)+body(0,8,5,0,9,ctor)+body(1,3,2,0,9,down)+body(2,3,1,0,9,init)+body(3,1,1,0,1,b'\x47')
def tag(t,b): return struct.pack('<HI',t<<6|63,len(b))+b
def rect(w,h):
    b=f'{16:05b}'+''.join(f'{v:016b}' for v in (0,w*20,0,h*20)); b+='0'*(-len(b)%8)
    return int(b,2).to_bytes(len(b)//8,'big')
body_=rect(200,100)+b'\0\x18'+struct.pack('<H',1)+tag(69,struct.pack('<I',8))+tag(82,struct.pack('<I',1)+b'\0'+abc)+tag(76,struct.pack('<HH',1,0)+b'Test\0')+tag(1,b'')+tag(0,b'')
open(sys.argv[1],'wb').write(b'FWS\x0b'+struct.pack('<I',len(body_)+8)+body_)
