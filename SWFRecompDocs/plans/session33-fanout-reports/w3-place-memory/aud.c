// LD_PRELOAD: records every live malloc block with its stack; on request searches all memory for pointers to doomed blocks
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <malloc.h>
#include <link.h>
#include <unistd.h>
extern void* __libc_malloc(size_t); extern void __libc_free(void*); extern void* __libc_calloc(size_t,size_t); extern void* __libc_realloc(void*,size_t);
#define F 6
#define CAP (1u<<20)
typedef struct { void* p; size_t sz; uintptr_t pc[F]; } E;
static E* t; static int on=-1, busy; static uint32_t nent; static uintptr_t base, dlo, dhi; static char exe[512];
extern void* __libc_stack_end;
static int cb(struct dl_phdr_info*i,size_t z,void*u){ if(base) return 0; base=i->dlpi_addr; for(int k=0;k<i->dlpi_phnum;k++) if(i->dlpi_phdr[k].p_type==PT_LOAD&&(i->dlpi_phdr[k].p_flags&PF_W)){dlo=base+i->dlpi_phdr[k].p_vaddr; dhi=dlo+i->dlpi_phdr[k].p_memsz;} return 1; }
static void init(void){ on=0; ssize_t n=readlink("/proc/self/exe",exe,511); if(n>0) exe[n]=0; if(!strstr(exe,"test_run")||!getenv("AUD_OUT")) return; busy=1; t=__libc_calloc(CAP,sizeof(E)); dl_iterate_phdr(cb,0); busy=0; on=t!=0; }
static uint32_t h(void*p){uintptr_t x=(uintptr_t)p>>4; x*=0x9E3779B97F4A7C15ull; return (x>>32)&(CAP-1);}
static void add(void*p){ if(on<0) init(); if(!on||!p||busy||nent>CAP/2) return; uint32_t i=h(p); while(t[i].p&&t[i].p!=(void*)1) i=(i+1)&(CAP-1); t[i].p=p; t[i].sz=malloc_usable_size(p); nent++;
 void**fp=__builtin_frame_address(0); fp=(void**)*fp; for(int k=0;k<F;k++){ t[i].pc[k]=0; if(fp&&(void*)fp<__libc_stack_end){ t[i].pc[k]=(uintptr_t)fp[1]; void**n=(void**)fp[0]; fp=n>fp?n:0; } } }
static void del(void*p){ if(on<=0||!p) return; uint32_t i=h(p); while(t[i].p&&t[i].p!=p) i=(i+1)&(CAP-1); if(t[i].p){t[i].p=(void*)1; nent--;} }
void* malloc(size_t n){void*p=__libc_malloc(n); if(on>0&&p) memset(p,0,malloc_usable_size(p)); add(p); return p;}
void* calloc(size_t a,size_t b){void*p=__libc_calloc(a,b); if(on>0&&p) memset(p,0,malloc_usable_size(p)); add(p); return p;}
void free(void*p){del(p); __libc_free(p);}
void* realloc(void*p,size_t n){del(p); void*q=__libc_realloc(p,n); if(on>0&&q&&n) memset((char*)q+n,0,malloc_usable_size(q)-n); add(q); return q;}
typedef struct { uintptr_t lo,hi; int kind; } D; static D* d; static int nd,cd;
static int cmp(const void*a,const void*b){ return ((D*)a)->lo<((D*)b)->lo?-1:((D*)a)->lo>((D*)b)->lo; }
static D* find(uintptr_t v){ int l=0,r=nd; while(l<r){int m=(l+r)/2; if(d[m].lo<=v) l=m+1; else r=m;} return l&&v<d[l-1].hi?&d[l-1]:0; }
static char seen[4096][200]; static int ns,lastns;
static void rep(FILE*o,const char*k){ for(int i=0;i<ns;i++) if(!strcmp(seen[i],k)) return; if(ns<4096) strcpy(seen[ns++],k); fprintf(o,"%s\n",k); }
void clipSweepAuditHook(int kind, void* p, size_t size){ if(on<=0) return;
 if(kind<3){ if(nd==cd){cd=cd?cd*2:256; busy=1; d=__libc_realloc(d,cd*sizeof(D)); busy=0;} d[nd++]=(D){(uintptr_t)p,(uintptr_t)p+size,kind}; return; }
 busy=1; if(nd){ qsort(d,nd,sizeof(D),cmp); static char fn[400]; if(!*fn) snprintf(fn,400,"%s.%d",getenv("AUD_OUT"),getpid()); FILE*o=fopen(fn,"a"); char b[200]; static int hdr; if(!hdr){hdr=1; char cwd[300]; if(!getcwd(cwd,300))cwd[0]=0; fprintf(o,"EXE %s CWD %s\n",exe,cwd);}
  for(uintptr_t a=dlo;a+8<=dhi;a+=8){ D*x=find(*(uintptr_t*)a); if(x){ snprintf(b,200,"S %d %lx",x->kind,(unsigned long)(a-base)); rep(o,b);} }
  for(uint32_t i=0;i<CAP;i++){ if(!t[i].p||t[i].p==(void*)1||find((uintptr_t)t[i].p)||t[i].p==(void*)d) continue; for(uintptr_t a=(uintptr_t)t[i].p,e=a+t[i].sz;a+8<=e;a+=8){ D*x=find(*(uintptr_t*)a); if(x){ snprintf(b,200,"H %d %lx %lx %lx %lx sz%zu off%lu",x->kind,t[i].pc[0]-base,t[i].pc[1]-base,t[i].pc[2]-base,t[i].pc[3]-base,t[i].sz,(unsigned long)(a-(uintptr_t)t[i].p)); if(t[i].sz<=64||t[i].sz==648){ char*q=b+strlen(b); snprintf(q,b+200-q," type@-16:%d",a-(uintptr_t)t[i].p>=16?*(int*)(a-16):-1); } rep(o,b);} } }
  fclose(o); if(ns>lastns){ lastns=ns; } } nd=0; busy=0; }

__attribute__((destructor)) static void fini(void){ if(on<=0||!ns) return; busy=1; char c[1500]; unsetenv("LD_PRELOAD"); snprintf(c,1500,"python3 -I %s/resolve.py %s %s.%d >> %s",getenv("AUD_DIR"),exe,getenv("AUD_OUT"),getpid(),getenv("AUD_OUT")); if(system(c)){} }
