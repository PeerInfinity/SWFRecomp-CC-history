#!/usr/bin/env python3
"""count_frame.py <build dir kept with SWF_KEEP_BUILD_DIR> <gfx|browser> <frames> <more frames> <tree>: link the kept build with a counting renderer; print callgrind Ir per frame."""
import subprocess,sys,re,os,glob
from concurrent.futures import ThreadPoolExecutor as P
d,mode=sys.argv[1:3]; frames=sys.argv[3:5]
R=sys.argv[5]
inc=f"{R}/SWFModernRuntime/include"
F=["-DUSE_WEBGPU","-DNDEBUG","-D_POSIX_C_SOURCE=200809L","-DMOCK_DATE_TIME=981152406000LL","-DMSAA_SAMPLES=4","-DHEADLESS_RENDER_ENABLED","-DVIEWPORT_WIDTH=800","-DVIEWPORT_HEIGHT=800",
 "-I.",f"-I{inc}",f"-I{inc}/actionmodern",f"-I{inc}/libswf",f"-I{inc}/memory",f"-I{R}/SWFModernRuntime/lib/c-hashmap",f"-I{inc}/rendering",f"-I{inc}/stb",f"-I{os.environ['DAWN_INSTALL']}/include","-w","-std=c17","-O2","-fno-strict-aliasing",'-DSWF_URL="file:///test.swf"',"-fcommon"]
F+=["-DOFFSCREEN_RENDER","-DHAS_DATA_FILES","-DHAS_CHILD_MOVIES"]
if mode=="browser":
    q=f"{d}/inc_browser"
    if not os.path.isdir(q): import shutil; shutil.copytree(inc,q)
    h=f"{q}/rendering/render_webgpu.h"; t=open(f"{inc}/rendering/render_webgpu.h").read()
    t=t.replace("#if !defined(__EMSCRIPTEN__) && !defined(OFFSCREEN_RENDER)","#if 0").replace("#ifdef OFFSCREEN_RENDER","#if 1"); open(h,"w").write(t)
B=[f.replace(inc,q) if mode=="browser" else f for f in F if f!="-DHEADLESS_RENDER_ENABLED" and (mode=="draw" or f!="-DOFFSCREEN_RENDER")]
o=f"{d}/o_{mode}"; os.makedirs(o,exist_ok=True)
def cc(src,out,fl):
    if os.path.exists(out) and src!='swf.c' and '--again' not in sys.argv: return
    r=subprocess.run(["gcc","-c",src,*fl,"-o",out],cwd=d,capture_output=True,text=True)
    if r.returncode: print(src,r.stderr[:1500]); sys.exit(1)
jobs=[]; objs=[]
for ob in glob.glob(f"{d}/*.o"):
    n=os.path.basename(ob)[:-2]
    if n in("render_webgpu","swf","stub") or n.startswith("zz"): continue
    if mode=="browser" and os.path.exists(f"{d}/{n}.c") and n not in("flashbang",):
        jobs+=[(n+".c",f"{o}/{n}.o",B)]; objs.append(f"{o}/{n}.o"); continue
    if mode!="gfx" and n in(("tag","action") if mode=="browser" else ("tag",)):
        jobs.append((n+".c",f"{o}/{n}.o",B)); objs.append(f"{o}/{n}.o")
    else: objs.append(ob)
for f in frames: jobs.append(("swf.c",f"{o}/swf{f}.o",(B if mode=="browser" else F)+[f"-DMAX_FRAMES={f}"]))
if mode=="browser":
    open(f"{d}/zz_shim.c","w").write("""__attribute__((weak)) void actionRewindCleanup(void*a){} __attribute__((weak)) void actionRenameMovieClip(const char*a,const char*b){} __attribute__((weak)) int actionGetFocusRectInfo(void*a){return 0;}""")
    jobs.append(("zz_shim.c",f"{o}/zz_shim.o",["-w"])); objs.append(f"{o}/zz_shim.o")
open(f"{d}/zz_ctx.c","w").write('#include <stdlib.h>\n#include "render_webgpu.h"\nvoid* stub_ctx(void){WebGPURenderContext*c=calloc(1,1<<20);c->renderer_ok=1;return c;}\n')
jobs.append(("zz_ctx.c",f"{o}/zz_ctx.o",B if mode=="browser" else F)); objs.append(f"{o}/zz_ctx.o")
import functools
with P(3) as p: list(p.map(lambda j:cc(*j),jobs))
RET={'render_webgpu_new':'(long)stub_ctx()','render_webgpu_dyn_room':'1','render_webgpu_init':'1'}
def run(f):
    ob=objs+[f"{o}/swf{f}.o"]
    libs=subprocess.check_output("pkg-config --libs libavcodec libavutil libswscale libjxr liblzma",shell=True,text=True).split()
    r=subprocess.run(["gcc",*ob,"-o",f"{o}/x{f}","-lm","-lz",*libs],capture_output=True,text=True)
    und=sorted(set(re.findall(r"undefined reference to `(\w+)'",r.stderr)))
    c="#include <stdio.h>\n#include <stdlib.h>\nstatic long n[%d];static int on;\nstatic const char*nm[]={%s};\nstatic void rep(void){FILE*f=fopen(getenv(\"CNT\"),\"w\");for(int i=0;i<%d;i++)if(n[i])fprintf(f,\"%%s %%ld\\n\",nm[i],n[i]);fclose(f);}\n"%(len(und)+1,",".join(f'"{u}"' for u in und)+',""',len(und))
    c+="static inline void hit(int i){if(!on){on=1;if(getenv(\"CNT\"))atexit(rep);}n[i]++;}\n"
    for i,u in enumerate(und):
      if u.startswith("g_"): c+=f"long {u}[8192];\n"
      else: c+=f"long {u}(void){{hit({i});{f"if(n[{i}]>={f})exit(0);" if u=="render_webgpu_poll" else ""}__asm__ volatile(\"pxor %%xmm0,%%xmm0\":::);return {RET.get(u,"0")};}}\n"
    open(f"{o}/stub{f}.c","w").write(c)
    subprocess.run(["gcc","-w","-O1","-c",f"{o}/stub{f}.c","-o",f"{o}/stub{f}.o"],check=True)
    r=subprocess.run(["gcc",*ob,f"{o}/stub{f}.o","-o",f"{o}/x{f}","-lm","-lz",*libs],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
    r=subprocess.run(["setarch","-R","valgrind","--tool=callgrind",f"--callgrind-out-file={o}/cg{f}",f"{o}/x{f}"],env={**os.environ,"CNT":f"{o}/cnt{f}"},cwd=d,capture_output=True,text=True)
    m=re.search(r"Collected : (\d+)",r.stderr)
    if not m: print(r.stderr[-800:]); sys.exit(1)
    cnt=dict(l.split() for l in open(f"{o}/cnt{f}")) if os.path.exists(f"{o}/cnt{f}") else {}
    return int(m[1]),{k:int(v) for k,v in cnt.items()}
with P(2) as p: (i0,c0),(i1,c1)=p.map(run,frames)
n=int(frames[1])-int(frames[0])
print(os.path.basename(d),mode,"Ir/frame",(i1-i0)//n)
print("  ",{k.replace("render_webgpu_",""):(c1[k]-c0.get(k,0))/n for k in c1 if c1[k]!=c0.get(k,0)})
