# state.py <results ref> <graphics run> <graphics hash> <ng run> <ng hash> <pixels pass> <pixels fail> <pixels rows> <code> [--write]
import json,subprocess,sys,collections
ref,gr,gh,nr,nh,pp,pf,pr,code=sys.argv[1:10]
D=ref
def sh(*a): return subprocess.run(a,capture_output=True,text=True,check=True).stdout
fs=[f for f in sh('git','ls-tree','-r','--name-only',D).split() if f.endswith('_results/results_graphics.json')]
c=collections.OrderedDict(); bare=[];var=0
for f in fs:
    d=json.loads(sh('git','show',f'{D}:{f}')); t=d if isinstance(d,list) else d.get('results',d.get('tests')); t=t if isinstance(t,list) else list(t.values())
    s=f.split('swfs/')[1].split('/_results')[0]
    if s=='from_shumway/avm1': continue   # nested suite, counted in from_shumway
    k=c.setdefault(s,collections.Counter())
    for x in t:
        k[x['status']]+=1
        if x['status']!='pass':
            if '__' in x['test']: var+=1
            else: bare.append((x['status'],s,x['test']))
known={'pass','ruffle_matched'}
rows=[];T=collections.Counter()
for s,k in sorted(c.items(),key=lambda z:-sum(z[1].values())):
    n=sum(k.values());f=n-k['pass']-k['ruffle_matched'];T.update(n=n,p=k['pass'],r=k['ruffle_matched'],f=f)
    e=(k['pass']+k['ruffle_matched'])/n*100
    rows.append(f"| {s} | {n} | {k['pass']} | {k['ruffle_matched']} | {f} | {'100' if f==0 else '%.1f'%e}% |")
eff=T['p']+T['r']
rows.append(f"| **total** | **{T['n']}** | **{T['p']}** | **{T['r']}** | **{T['f']}** | **{eff/T['n']*100:.1f}%** |")
fail=[f"`{s.replace('from_avmplus','').strip('/')+'/' if s!='from_avmplus' else ''}{t}`" for st,s,t in bare if st!='ruffle_matched']
rm=[f"{s}/{t}" for st,s,t in bare if st=='ruffle_matched']
fx=len(json.load(open('ruffle-tests/flash_fixes/fixes.json')))
print(dict(T),'variants',var,'bare fail',len(fail),'bare rm',len(rm),'fixes',fx);print(rm)
p='SWFRecompDocs/plans/PROJECT_STATE.md';s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
def span(a,b,new):
    global s
    assert s.count(a)==1,a[:60]; i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
r("On the graphics run of 2026-12-24,","On the graphics run of 2026-12-25,")
r("**As of:** 2026-12-24, after fan-out session 32 (code `d69e2afb5`).",f"**As of:** 2026-12-25, after fan-out session 33 (code `{code}`).")
r("Source: the s32 FINAL runs. Graphics `51735087421` (results `533cd79d3`); no-graphics `51735102746` (results `9b505799c`).",f"Source: the s33 FINAL runs. Graphics `{gr}` (results `{gh}`); no-graphics `{nr}` (results `{nh}`).")
r("(trace, §31 = s30)","(trace, §34 = s33)"); r("(pixels, §29 = s30)","(pixels, §32 = s33)")
span("| from_avmplus | 1574","\n\n**Read \"effective\"",'\n'.join(rows))
r("- 133 of the 160 rows that do not pass",f"- {var} of the {T['n']-T['p']} rows that do not pass")
r("- Hidden work on bare rows: 18 rm + 9 failing.",f"- Hidden work on bare rows: {len(rm)} rm + {len(fail)} failing.")
span("**The 9 failing bare rows**","\n\n### Pixels",f"**The {len(fail)} failing bare rows**, all with a verdict in `NO_GO_REGISTER.md` §1a: "+', '.join(fail)+'.')
r("- **711 pass / 71 fail** (interim runs and every named move: arc §33).",f"- **{pp} pass / {pf} fail** (interim runs: arc §34; every named move: the ledger in the history repo).\n- s33 Flash models: edges by the SWF version of the root movie; mask edges, morphs, loaded movies and text at HIGH; \"advanced\" text with alignment zones; gradients and blends in whole levels; cached clips as bitmaps (playbook §32). Browser builds draw these edges too, by default.")
r("- 188 entries correct",f"- {fx} entries correct")
r("- Flash-exact HIGH AA: DONE in s32 for fills and strokes in graded builds (","- Flash-exact HIGH AA: DONE in s32 for fills and strokes, in s33 for masks, text and browser builds (")
r("rm 147 → 86, 103 new rows; flash_fixes 104 → 188 |",f"rm 147 → 86, 103 new rows; flash_fixes 104 → 188 |\n| **s33 (2026-12-25)** | **{eff} / {T['n']}** | **{pp} / {int(pp)+int(pf)}** | trace passes 5237 → {T['p']}, rm 86 → {T['r']}, {T['n']-5397} new rows; flash_fixes 188 → {fx} |")
r("| **s32 (2026-12-24)** | **5323 / 5397** | **711 / 782** |","| s32 (2026-12-24) | 5323 / 5397 | 711 / 782 |")
span("## 2. Worth doing: corpus","## 3. Not worth doing",f"""## 2. Worth doing: corpus (ranked; detail in arc §34.4 and playbook §32)

The trace axis is nearly done: {len(bare)} bare rows do not pass, and each has a verdict in register §1a or in `ruffle-tests/policy/`. The best value left is in pictures and in what games do that no test does.

1. **"Advanced" text:** near ties in "pixel" fields (one capture with a picture per glyph pair at 1/20 px pen steps would settle them), the ramp of `duplicate_font`, zones shared by fonts with the same outlines. `from_shumway/acid/acid-text*` holds most of the wrong channels left.
2. **AVM1 mouse, not captured yet:** two overlapping buttons that both have methods; `enabled = false` on a clip with clip events or `trackAsMenu`; in the browser, a plain button can still be entered with the mouse button held.
3. **Pictures at HIGH:** curve steps of circles (register §1b); `hqs_cxform_alpha`; the crop of a nested clip with a blend mode; blur alone.
4. **Goldens:** root pictures for the rows in `ruffle-tests/wrapper_goldens.txt`, which were recorded inside a version-13 movie.
5. **Browser:** `HIGH_SCENE` and `EXACT_BLEND` are off there (69 of 437 pictures have more pixels off than the graded build). Needs a real-GPU timing first.
6. **AVM1 names:** `SetVariable` with `this.v` or `:v` sets nothing in Flash; in SWF 6 a clip called `number` or `object` is hidden by the global class.

""")
r("  - FlashType `acid-textfield`;\n","")
r("  - Flash-exact HIGH AA for text, mask edges and real-time builds (fills and strokes: DONE in s32).","  - AVM1 fields without \"use outlines\" while `embedFonts` is false (Flash uses the machine's font).")
r("Flash-exact HIGH AA exists since s32, in graded builds only: it costs 14 to 26 ms of CPU per frame for 300 moving shapes (`NO_GO_REGISTER.md` §1b), so the ladder reopens on a cheaper scan or a new N-specific measurement.","Flash-exact HIGH edges are the browser's default since s33 and cost N no frames on a real GPU (`NO_GO_REGISTER.md` §1b), so the condition for reopening the ladder is met; whether to is the maintainer's decision.")
if '--write' in sys.argv: open(p,'w').write(s); print('written')
