"""leg.py TREE LIST OUTDIR MODE LO HI [asan] : runs rows LO..HI of LIST with TREE's runtime, one record a row"""
import sys,os,subprocess,hashlib,re,json,tempfile
from pathlib import Path
tree,lst,out,mode,lo,hi=sys.argv[1:7]; asan=sys.argv[7:]==['asan']
S=os.environ['ROWS']   # the tests/swfs directory
o=Path(out); o.mkdir(parents=True,exist_ok=True)
rows=[l.split('\t') for l in open(lst).read().split('\n') if l][int(lo):int(hi)]
for c,n in rows:
    key=(c+'__'+n).replace('/','__'); f=o/(key+'.txt')
    if f.exists(): continue
    td=str(Path(S)/c/n); parent,name=os.path.split(td)
    cmd=[sys.executable,tree+'/ruffle-tests/verify_output.py','--test',name,'--tests-dir',parent,'--verbose','--diff','--mode',mode,'--json',str(o/(key+'.json'))]
    if mode=='graphics': cmd+=['--images','--image-out-dir',str(o/(key+'.img'))]
    if asan: cmd=[cmd[0],str(Path(__file__).parent/'asv.py'),tree]+cmd[2:]+['--asan']
    with tempfile.TemporaryDirectory(prefix='leg_') as bd:   # every picture, by md5
        env=dict(os.environ)
        if mode=='graphics': env['SWF_KEEP_BUILD_DIR']=bd
        try: r=subprocess.run(cmd,capture_output=True,text=True,timeout=400,errors='replace',env=env); t=r.stdout+r.stderr
        except subprocess.TimeoutExpired: t='LEG TIMEOUT'
        if mode=='graphics': t+='\n'.join(['']+[f'PNG {p.relative_to(bd)} {hashlib.md5(p.read_bytes()).hexdigest()}' for p in sorted(Path(bd).rglob('*.png'))])
    f.write_text(t)
