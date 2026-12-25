"""avm1_loaded_movie_outer_goto: gotos on a loaded movie's root that its PARENT
issues (method, tellTarget, a handler on the holder), for a timeline holder (t)
and a createEmptyMovieClip holder (h)."""
import sys, os
import make_mouse_probes as M
from make_mouse_probes import *
GOTO = lambda n: op(0x81, struct.pack('<H', n))
child = swf(8, square(1, 40, (255,0,0)) , [plain(1,1,10,10) + doaction(trace_this(' c1') + STOP)] + [plain(k,1,10*k,10) + doaction(trace_this(' c%d' % k)) for k in (2,3)] , w=160, h=60)
ex = {1: callm('_root','createEmptyMovieClip','h',5) + callm('t','loadMovie','child.swf') + callm('h','loadMovie','child.swf'),
  6: callm('h','gotoAndStop',3), 8: callm('t','gotoAndStop',2), 10: callm('h','gotoAndStop',1), 12: callm('t','gotoAndStop',1),
  17: settarget('h') + GOTO(2) + settarget(''), 19: settarget('t') + GOTO(2) + settarget(''), 21: callm('h','gotoAndPlay',1), 23: callm('t','gotoAndPlay',2)}
f = [(place(1,1,'t',0,0) if n == 1 else b'') + doaction(push('p%d' % n) + TRACE + ex.get(n, b'') + (push('p%d end' % n) + TRACE if n in ex else b'') + (STOP if n == 28 else b'')) for n in range(1, 29)]
d = os.path.join(sys.argv[1], 'avm1_loaded_movie_outer_goto'); os.makedirs(d, exist_ok=True)
open(d+'/test.swf','wb').write(swf(8, sprite(1,[b'']), f, w=200, h=100)); open(d+'/child.swf','wb').write(child); open(d+'/test.toml','w').write('num_frames = 30\n'); open(d+'/output.txt','a').close()
