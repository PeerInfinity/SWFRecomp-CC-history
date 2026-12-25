"""asv.py TREE args... : TREE's verify_output.py, --asan with ccache, going on after a report (the file on disk is not touched).
Runs each binary twice: as graded, and with a collection and a clip sweep before every frame."""
import sys,os
p=sys.argv[1]+'/ruffle-tests/verify_output.py'; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
rep('shutil.which("ccache") and not asan:','shutil.which("ccache"):')
rep('"-fno-omit-frame-pointer", "-g"]','"-fno-omit-frame-pointer", "-g1", "-fsanitize-recover=address"]')
rep('max_stderr = 100 if args.asan else 20','max_stderr = 20')
c='raw_output, rc, run_stderr = run_binary(build_dir, event_file=event_file,\n                                                    extra_env=run_env if run_env else None)'
rep(c,c+'\n            _twice(raw_output, rc, run_stderr, lambda e: run_binary(build_dir, event_file=event_file, extra_env=dict(run_env or {}, **e)))')
if os.environ.get('ASV_O0'): rep('opt_level = "-O1"','opt_level = "-O0"'); s=s.replace('"-g1"','"-g"')
def _twice(out,rc,err,run):
    k=os.environ['ASAN_ERR'][:-4]
    def put(n,rc,out,err):
        open(n+'.err','w').write(f'rc={rc}\n'+(err or '')); open(n+'.out','w').write(out or '')
    put(k,rc,out,err)
    out,rc,err=run({'SWF_GC_CADENCE':'1','SWF_CLIP_SWEEP':'1'}); put(k+'__gc1',rc,out,err)
sys.path.insert(0,os.path.dirname(p)); sys.argv=[p]+sys.argv[2:]
exec(compile(s,p,'exec'),{'__name__':'__main__','__file__':p,'_twice':_twice})
