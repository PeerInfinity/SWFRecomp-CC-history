"""order_gen.py OUT LIB : movies that print the order of for..in over objects, arrays, clips and _root with random
names (mixed case, repeated along a prototype chain), some hidden or deleted, for SWF 5 to 8."""
import sys,random
from pathlib import Path
sys.path.insert(0,sys.argv[2])
from avm1asm import *
out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
NEW=b'\x40'; DELETE=b'\x3a'+POP
for v in (5,6,7,8):
    for seed in range(4):
        r=random.Random(100*v+seed)
        def name():
            s=''.join(r.choice('abAB') for _ in range(r.randint(1,4)))
            return s if r.random()<.8 else str(r.randint(0,40))
        code=b''
        for o,make in (('o1',push(0,'Object')+NEW),('o2',push(0,'Object')+NEW),('o3',push(0)+b'\x42')):
            code+=set_var(o,make)
        code+=call_method(get_var('_root'),'createEmptyMovieClip','o4',1)
        code+=set_member(get_var('o1'),'__proto__',get_var('o2'))+set_member(get_var('o3'),'__proto__',get_var('o2'))
        for i in range(400):
            o=r.choice(('o1','o2','o3','o4','_root')); n=name()
            if o=='_root': n='v'+n
            x=r.random()
            if x<.75: code+=set_member(get_var(o),n,i)
            elif x<.88: code+=get_var(o)+push(n)+DELETE
            else: code+=push(r.choice((1,0)),1)[0:0]+push(1,n,)[0:0]+(push(1)+push(n)+get_var(o)+push(3)+push('ASSetPropFlags')+CALL_FUNCTION+POP)
        for o in ('o1','o2','o3','o4','_root'):
            code+=for_in_concat(get_var(o),'zz')+trace_expr(o+' ',get_var('zz'))
        swf_file(out/f'order_v{v}_{seed}.swf',[do_action(code+STOP)],version=v)
