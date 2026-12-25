"""build.py TREE MODE(ng|gfx) SWF OUTDIR FRAMES [plain|trk|asan] : builds a movie with the tree's own compile_native, keeps OUTDIR"""
import sys,os,shutil
from pathlib import Path
tree,mode,swf,out,frames,kind=sys.argv[1:7]; W=Path(__file__).parent
sys.path.insert(0,tree+'/ruffle-tests')
import verify_output as V
out=Path(out).resolve(); td=out/'test'; bd=out/'build'; td.mkdir(parents=True); bd.mkdir()
shutil.copy(swf,td/'test.swf')
ok,e=V.recompile_swf(td,force=True); assert ok,e
real=shutil.copy2
def cp(s,d,*a,**k):
    r=real(s,d,*a,**k); n=Path(s).name
    if n in('swf_core.c','swf.c','avm2_main.c') and kind=='trk':
        p=Path(d)/n if Path(d).is_dir() else Path(d); t=p.read_text()
        key='swfGcMaybeCollect(app_context);' if n!='avm2_main.c' else 'heap_tick_mark(ctx->app);'
        assert key in t,n
        p.write_text(t.replace(key,key+' {extern void trk_tick(void); trk_tick();}'))
    return r
V.shutil.copy2=cp
if kind=='trk':
    (out/'flags').write_text('-O2 -DHEAP_PASSTHROUGH -g1 -fno-omit-frame-pointer -fno-optimize-sibling-calls'); os.environ['SWFRECOMP_OPT_LEVEL']=f'@{W}/trkflags'
    (W/'trkflags').write_text((out/'flags').read_text()); shutil.copy(W/'trk.c',bd/'trk.c')
if os.environ.get('XFLAGS') and kind=='plain':
    (out/'flags').write_text('-O2 '+os.environ['XFLAGS']); os.environ['SWFRECOMP_OPT_LEVEL']=f'@{out}/flags'
os.environ.setdefault('SWFRECOMP_COMPILE_TIMEOUT','2400')
ok,e=V.compile_native(td,int(frames),bd,mode='graphics' if mode=='gfx' else 'no-graphics',asan=kind=='asan',use_ccache=True)
print('OK' if ok else 'FAIL '+e[-3000:])
