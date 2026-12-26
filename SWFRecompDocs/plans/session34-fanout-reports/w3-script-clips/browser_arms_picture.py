#!/usr/bin/env python3
"""brow.py <tree> <tests dir> <test> <samples> <out.png> [frame]: a picture painted by the browser arms, natively, through Dawn.
All of the runtime but render_webgpu.c is compiled without OFFSCREEN_RENDER; needs $DAWN_INSTALL. Works in $BROW_DIR (default: ./brow)."""
import subprocess,sys,os,glob,re,shutil
from concurrent.futures import ThreadPoolExecutor as P
R,D,t,smp,out=sys.argv[1:6]; fr=int(sys.argv[6]) if len(sys.argv)>6 else 3
S=os.path.abspath(os.environ.get("BROW_DIR",".")); DAWN=os.environ["DAWN_INSTALL"]; d=f"{S}/brow/{os.path.basename(R)}/{t}"; os.makedirs(d,exist_ok=True)
subprocess.run(["python3",f"{R}/ruffle-tests/verify_output.py",f"--tests-dir={D}",f"--test={t}","--mode=graphics"],env={**os.environ,"SWF_KEEP_BUILD_DIR":d,"SWFRECOMP_COMPILE_TIMEOUT":"2400"},capture_output=True)
inc=f"{R}/SWFModernRuntime/include"; q=f"{S}/brow/{os.path.basename(R)}/inc"
if not os.path.isdir(q): shutil.copytree(inc,q)
x=open(f"{inc}/rendering/render_webgpu.h").read().replace("#if !defined(__EMSCRIPTEN__) && !defined(OFFSCREEN_RENDER)","#if 0").replace("#ifdef OFFSCREEN_RENDER","#if 1")
if open(f"{q}/rendering/render_webgpu.h").read()!=x: open(f"{q}/rendering/render_webgpu.h","w").write(x)
F=["-DUSE_WEBGPU","-DNDEBUG","-D_POSIX_C_SOURCE=200809L","-DMOCK_DATE_TIME=981152406000LL",f"-DMSAA_SAMPLES={smp}","-DHAS_CHILD_MOVIES","-DHAS_DATA_FILES",f"-DMAX_FRAMES={fr+5}","-I.",*[f"-I{q}{s}" for s in("","/actionmodern","/libswf","/memory","/rendering","/stb")],f"-I{R}/SWFModernRuntime/lib/c-hashmap",f"-I{DAWN}/include","-w","-std=c17","-O1","-fno-strict-aliasing",'-DSWF_URL="file:///test.swf"',f"-ffile-prefix-map={d}=."]
open(f"{d}/zz_drive.c","w").write('''#include <stdlib.h>
#include <stdio.h>
#include "render_webgpu.h"
static int n;
extern WebGPURenderContext* context;
int __real_render_webgpu_poll(void*);
int __wrap_render_webgpu_poll(void* c){ int q=__real_render_webgpu_poll(c); n++;
 if(n==%d)render_webgpu_request_capture(context);
 if(n==%d){for(int i=0;i<3;i++)__real_render_webgpu_poll(c);int r=render_webgpu_save_png(context,getenv("OUT"));fflush(0);_Exit(0);} return q; }
__attribute__((weak)) void actionRewindCleanup(void*a){} __attribute__((weak)) void actionRenameMovieClip(const char*a,const char*b){} __attribute__((weak)) int actionGetFocusRectInfo(void*a){return 0;}
void* findMovieEntry(const char*n) __attribute__((weak)); void* findMovieEntry(const char*n){return 0;} void* getMovieEntryAt(int i) __attribute__((weak)); void* getMovieEntryAt(int i){return 0;}
#define W(x) __attribute__((weak)) long x[4096];
W(g_ime_commit_pending) W(g_ime_commit_text) W(g_ime_compose_pending) W(g_ime_compose_text) W(g_text_input_ring) W(g_text_input_ring_head) W(g_text_input_ring_tail) W(g_window_focus_lost)
''' % (fr,fr+1))
os.makedirs(f"{d}/ob",exist_ok=True); objs=[]; jobs=[]
for c in sorted(glob.glob(f"{d}/*.c")):
    n=os.path.basename(c)[:-2]
    if n in("stub","zz_shim","zz_ctx","zz_browser_arm_shim","flashbang"): continue
    if n=="render_webgpu": jobs.append((n+".c",n,[*F,"-DOFFSCREEN_RENDER","-DHEADLESS_RENDER_ENABLED"])); continue
    jobs.append((n+".c",n,F))
def cc(j):
    r=subprocess.run(["ccache","gcc","-c",j[0],*j[2],"-o",f"ob/{j[1]}.o"],cwd=d,capture_output=True,text=True,env={**os.environ,"CCACHE_NOHASHDIR":"1"})
    if r.returncode: print(j[0],r.stderr[:1000])
    return f"{d}/ob/{j[1]}.o"
with P(3) as p: objs=list(p.map(cc,jobs))
libs=subprocess.check_output("pkg-config --libs libavcodec libavutil libswscale libjxr liblzma",shell=True,text=True).split()
r=subprocess.run(["gcc",*objs,"-Wl,--wrap=render_webgpu_poll","-o",f"{d}/brow","-lm","-lz",f"{DAWN}/lib/libwebgpu_dawn.a","-lstdc++","-lpthread","-ldl",*libs],capture_output=True,text=True)
if r.returncode: print("\n".join(l for l in r.stderr.splitlines() if "undefined" in l or "multiple" in l)[:2500]); sys.exit(1)
r=subprocess.run([f"{d}/brow"],cwd=d,env={**os.environ,"OUT":out},capture_output=True,text=True,timeout=100)
print(t,"rc",r.returncode,os.path.exists(out)); print(r.stdout[-300:],r.stderr[:900]) if not os.path.exists(out) else 0
