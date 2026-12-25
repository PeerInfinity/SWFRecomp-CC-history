// allocation census: every malloc of the process, by call stack
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <malloc.h>
extern void* __libc_malloc(size_t); extern void __libc_free(void*); extern void* __libc_calloc(size_t,size_t); extern void* __libc_realloc(void*,size_t);
#define F 7
#define CAP (1u<<23)
typedef struct { void* p; uint32_t sz; uint32_t site; } E;
typedef struct { uintptr_t pc[F]; long n, bytes; long n0, b0; } S;
static E* t; static S s[8192]; static uint32_t ns=1; static int busy; static long live, livep; static uint32_t nent;
static uint32_t h(void*p){uintptr_t x=(uintptr_t)p>>4; x*=0x9E3779B97F4A7C15ull; return (x>>32)&(CAP-1);}
extern void* __libc_stack_end;
static uint32_t site(void){ uintptr_t pc[F]={0}; void** fp=__builtin_frame_address(0); fp=(void**)*fp; int k=0;
 while(k<F && (void*)fp<__libc_stack_end && fp){ void**n=(void**)fp[0]; pc[k++]=(uintptr_t)fp[1]; if(n<=fp) break; fp=n; }
 uint64_t hh=14695981039346656037ull; for(int i=0;i<F;i++) hh=(hh^pc[i])*1099511628211ull; uint32_t i=hh%8191;
 for(;;i=(i+1)%8191){ if(s[i].pc[0]==0){ if(ns>7000) return 8191; memcpy(s[i].pc,pc,sizeof pc); ns++; return i;} if(!memcmp(s[i].pc,pc,sizeof pc)) return i; } }
static void add(void*p,size_t z){ if(!p||busy) return; if(!t){busy=1; t=__libc_calloc(CAP,sizeof(E)); busy=0;} if (nent>CAP/2) return; uint32_t i=h(p); while(t[i].p && t[i].p!=(void*)1) i=(i+1)&(CAP-1);
 t[i].p=p; z=malloc_usable_size(p); t[i].sz=z; uint32_t k=site(); t[i].site=k; s[k].n++; s[k].bytes+=z; live+=z; nent++; }
static void del(void*p){ if(!p||!t) return; uint32_t i=h(p); while(t[i].p && t[i].p!=p) i=(i+1)&(CAP-1); if(!t[i].p) return; t[i].p=(void*)1; S*q=&s[t[i].site]; q->n--; q->bytes-=t[i].sz; live-=t[i].sz; nent--; }
void* malloc(size_t n){void*p=__libc_malloc(n); add(p,n); return p;}
void* calloc(size_t a,size_t b){void*p=__libc_calloc(a,b); add(p,a*b); return p;}
void free(void*p){del(p); __libc_free(p);}
void* realloc(void*p,size_t n){del(p); void*q=__libc_realloc(p,n); add(q,n); return q;}
static int cmp(const void*a,const void*b){ long x=s[*(int*)a].bytes-s[*(int*)a].b0,y=s[*(int*)b].bytes-s[*(int*)b].b0; return x<y?1:x>y?-1:0; }
extern char __executable_start;
extern unsigned swfMemLiveObjects(void), swfMemLiveArrays(void);
extern int child_mc_count;
void trk_tick(void){ static int tick; tick++; const char*e=getenv("TRK_TICKS"); if(!e) e="10,50,200,1000"; char b[16]; snprintf(b,16,",%d,",tick); char q[200]; snprintf(q,200,",%s,",e); if(!strstr(q,b)) return;
 static int prev; long d=tick-prev; fprintf(stderr,"[trk] tick %d live %ld bytes in %u blocks; objects %u arrays %u clip slots %d; since tick %d: %+.0f bytes/tick\n",tick,live,nent,swfMemLiveObjects(),swfMemLiveArrays(),child_mc_count,prev,(double)(live-livep)/d); livep=live;
 if(getenv("TRK_SITES")){ static int o[8192]; for(int i=0;i<8192;i++)o[i]=i; busy=1; qsort(o,8192,4,cmp); for(int k=0;k<atoi(getenv("TRK_SITES"));k++){S*x=&s[o[k]]; if(x->bytes-x->b0<=0)break; fprintf(stderr,"[site] n%+.1f/tick b%+.0f/tick :",(double)(x->n-x->n0)/d,(double)(x->bytes-x->b0)/d); for(int f=0;f<F;f++) fprintf(stderr," %lx",(unsigned long)(x->pc[f]-(x->pc[f]>=(uintptr_t)&__executable_start?(uintptr_t)&__executable_start:0))); fprintf(stderr,"\n");} busy=0; }
 for(int i=0;i<8192;i++){s[i].n0=s[i].n;s[i].b0=s[i].bytes;} prev=tick; }
