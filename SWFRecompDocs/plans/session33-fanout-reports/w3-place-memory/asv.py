"""asv.py TREE args... : TREE's verify_output.py with ccache also for --asan (the source on disk is not touched)"""
import sys,os
p=sys.argv[1]+'/ruffle-tests/verify_output.py'; s=open(p).read()
a='shutil.which("ccache") and not asan:'; assert s.count(a)==1
s=s.replace(a,'shutil.which("ccache"):').replace('"-fno-omit-frame-pointer", "-g"]','"-fno-omit-frame-pointer", "-g1"]')
sys.path.insert(0,os.path.dirname(p)); sys.argv=[p]+sys.argv[2:]
exec(compile(s,p,'exec'),{'__name__':'__main__','__file__':p})
