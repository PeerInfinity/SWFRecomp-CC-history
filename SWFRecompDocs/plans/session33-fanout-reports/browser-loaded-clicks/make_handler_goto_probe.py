import sys; from make_mouse_probes import *
d=sys.argv[1]
ch=swf(8,b'',[doaction(trace_this(' c1')+STOP),doaction(trace_this(' c2'))],w=50,h=50)
fn=lambda p: get(p)+push('onEnterFrame')+deffunc1('',[],trace_this(' ef')+callm('this','gotoAndStop',2))+SETMEM
un=lambda p: get(p)+push('onEnterFrame')+push(UNDEF)+SETMEM+trace_concat(p+' ',typeof_(p+'.onEnterFrame'))
f=[place(1,1,'t')+doaction(callm('_root','createEmptyMovieClip','h',5)+callm('_root','createEmptyMovieClip','e',6)+callm('h','loadMovie','child.swf')),b'',b'',
 doaction(fn('h')+fn('e')+fn('t')),doaction(push('p5')+TRACE+un('h')+un('e')+un('t')),doaction(push('p6')+TRACE),doaction(push('p7')+TRACE+STOP)]
open(d+'/test.swf','wb').write(swf(8,sprite(1,[b'']),f)); open(d+'/child.swf','wb').write(ch); open(d+'/test.toml','w').write('num_frames = 9\n')
