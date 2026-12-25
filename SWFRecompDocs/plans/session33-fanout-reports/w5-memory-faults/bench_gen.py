"""gen.py OUT : movies that measure for..in and the first string constant.
forin_<kind>_<n>: one object (array, clip) with n named properties; 20 for..in walks over it.
const_<n>: one constant pool whose FIRST string is pushed n times (a loop, one frame)."""
import sys
from pathlib import Path
R=Path(__file__).resolve()
for up in R.parents:
    if (up/'ruffle-tests').is_dir(): sys.path.insert(0,str(up/'ruffle-tests/tests/swfs/regression/_lib')); break
else: sys.path.insert(0,sys.argv[2])
from avm1asm import *
out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
INC=b'\x50'; LESS2=b'\x48'
def loop(var,n,body):
    test=get_var(var)+push(n)+LESS2+b'\x12'            # !(var < n)
    step=body+set_var(var,get_var(var)+INC)
    l=test+if_(len(step)+5)+step
    return set_var(var,0)+l+jump(-(len(l)+5))
def walk(obj):                                          # for (k in obj) c++   (r0 = name)
    body=set_var('c',get_var('c')+INC)
    t=store_register(0)+push(None)+EQUALS2
    l=t+if_(len(body)+5)+body
    return get_var(obj)+ENUMERATE2+l+jump(-(len(l)+5))
for kind in('object','array','clip'):
    for n in(200,800,3200):
        make={'object':set_var('o',push(0,'Object')+b'\x40'),'array':set_var('o',push(0)+b'\x42'),
              'clip':call_method(get_var('_root'),'createEmptyMovieClip','o',1)}[kind]
        fill=loop('i',n,get_var('o')+concat('name',get_var('i'))+get_var('i')+SET_MEMBER)
        code=make+fill
        for walks in(0,20):
            c=code+set_var('c',0)+(loop('j',walks,walk('o')) if walks else b'')+trace_expr('c ',get_var('c'))+STOP
            swf_file(out/f'forin_{kind}_{n}_{walks}.swf',[do_action(c)],version=8)
for n in(0,20000):
    c=push('the first constant of the movie, forty-eight bytes')+POP+loop('i',n,push('the first constant of the movie, forty-eight bytes')+POP)+trace_expr('i ',get_var('i'))+STOP
    swf_file(out/f'const_{n}.swf',[do_action(c)],version=8)
