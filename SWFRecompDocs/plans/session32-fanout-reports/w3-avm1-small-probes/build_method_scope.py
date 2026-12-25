"""Probe: does a function called as a method see its caller's local variables? SWF 5 to 8. And a loop for instruction counts."""
import sys, pathlib, struct
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / 'ruffle-tests/tests/swfs/regression/_lib'))
from avm1asm import *
from avm1asm import _rec
LESS2=_rec(0x48); NOT=_rec(0x12); LOCAL=_rec(0x3C); RET=_rec(0x3E); INC=_rec(0x50)
def fn(params, body):
    p=b'\0'+struct.pack('<H',len(params))+b''.join(x.encode()+b'\0' for x in params)+struct.pack('<H',len(body))
    return b'\x9B'+struct.pack('<H',len(p))+p+body
def local(n,c): return push(n)+c+LOCAL
def callf(n,*a): return b''.join(push(v) for v in reversed(a))+push(len(a),n)+CALL_FUNCTION+POP
def tr(l): return trace_expr(l+' param=',get_var('v'),' local=',get_var('w'),' timeline=',get_var('t'))
def body(ver):
    b=set_var('t','T')+set_var('o',push(0,'Object')+_rec(0x40))+set_var('k',call_method(get_var('_root'),'createEmptyMovieClip','k',1,discard=False)) if ver>5 else set_var('t','T')+set_var('o',push(0,'Object')+_rec(0x40))
    b+=set_var('f',fn([],tr('  callee')))
    b+=set_member(get_var('o'),'m',get_var('f'))
    b+=set_member(get_var('o'),'outer',fn(['v'],local('w',push('W'))+trace_str('own object')+call_method(get_var('this'),'m')))
    b+=set_member(get_path('String','prototype'),'m',get_var('f'))+set_member(get_path('Number','prototype'),'m',get_var('f'))
    inner=local('w',push('W'))+trace_str('function f()')+callf('f')
    inner+=trace_str('o.m()')+call_method(get_var('o'),'m')
    inner+=trace_str('"s".m()')+call_method(push('s'),'m')+trace_str('(5).m()')+call_method(push(5),'m')
    inner+=trace_str('f.call')+call_method(get_var('f'),'call',get_var('o'))
    inner+=trace_str('new f')+push(0,'f')+_rec(0x40)+POP
    if ver>5: inner+=set_member(get_var('k'),'m',get_var('f'))+trace_str('k.m()')+call_method(get_var('k'),'m')
    inner+=local('g',fn([],tr('  closure')))+set_member(get_var('o'),'g',get_var('g'))+trace_str('o.g() defined here')+call_method(get_var('o'),'g')
    b+=set_var('caller',fn(['v'],inner))+callf('caller','V')
    b+=trace_str('from outside: o.g()')+call_method(get_var('o'),'g')
    b+=call_method(get_var('o'),'outer','V2')
    b+=trace_str('done')
    return b
for v in (5,6,7,8):
    swf_file(HERE / f'method_scope_swf{v}.swf',[do_action(body(v)+STOP)],version=v)
b=set_var('o',push(0,'Object')+_rec(0x40))+set_member(get_var('o'),'n',0)+set_member(get_var('o'),'m',fn(['a'],set_member(get_var('this'),'n',get_var('a'))))
cond=get_var('i')+push(100000)+LESS2+NOT
loop=call_method(get_var('o'),'m',7)+push('i')+get_var('i')+INC+SET_VARIABLE
w=cond+if_(len(loop)+5)+loop
fb=local('i',push(0))+w+jump(-(len(w)+5))
b+=set_var('run',fn([],fb))+callf('run')+trace_expr(get_path('o','n'))+STOP
swf_file(HERE / 'method_loop.swf',[do_action(b)],version=7)
