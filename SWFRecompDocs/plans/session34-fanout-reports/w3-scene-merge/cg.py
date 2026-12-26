"""cg.py KEPT OUT JOBS TAGS(comma) SETS(comma) names...: M instructions a frame, frames 4 on. SETS: off scene blend both"""
import os,re,subprocess,sys,json
from concurrent.futures import ThreadPoolExecutor
K,out,jobs,tags,sets=sys.argv[1:6]; names=sys.argv[6:]; os.makedirs(out,exist_ok=True)
S=dict(off=('0','0'),scene=('1','0'),blend=('0','1'),both=('1','1'))
def run(a):
    n,t,s=a; d=f'{K}/bench/{n}'; f=f'{out}/{n}.{t}.{s}.cg'
    e=dict(os.environ,TZ='NPT-5:45',RENDER_NULL='1',SWF_PARTIAL_UPLOAD='1',SWF_HIGH_SCAN='2',SWF_HIGH_SCENE=S[s][0],SWF_EXACT_BLEND=S[s][1],CAPTURE_TRIGGERS='x:iteration:9999',CAPTURE_OUTPUT_DIR=out)
    x=subprocess.run(['valgrind','--tool=callgrind',f'--callgrind-out-file={f}',f'{d}/test_run{"" if t=="m" else "."+t}'],cwd=out,env=e,capture_output=True,text=True,errors='replace').stderr
    tot=int(re.findall(r'^(?:totals|summary): (\d+)',open(f).read(),re.M)[-1]); fr=len([l for l in x.splitlines() if l.startswith('RC ')])
    return (n,s,t),tot/1e6/max(fr-4,1),fr
R={}
with ThreadPoolExecutor(int(jobs)) as p:
    for k,v,fr in p.map(run,[(n,t,s) for n in names for s in sets.split(',') for t in tags.split(',')]): R[k]=v; print(*k,f'{v:.1f} M/frame  frames {fr}',flush=True)
T=tags.split(',')
if len(T)==2:
    for n in names:
        for s in sets.split(','): a,b=R[n,s,T[0]],R[n,s,T[1]]; print(f'| {n} | {s} | {a:.1f} | {b:.1f} | {100*(b/a-1):+.0f} % |')
