# mip_ab_win.py: mean frame CPU of the three mip probes, interleaved, real GPU. ~6 s per visit.
import json, time
from playwright.sync_api import sync_playwright
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(headless=False, args=["--enable-unsafe-webgpu", "--ignore-gpu-blocklist"])
    for rnd in range(3):
        for n in ("mip6", "mip5", "mip4"):
            pg = b.new_page(viewport={"width": 720, "height": 760})
            pg.goto("http://localhost:8011/demo.html?test=avm2/%s&perfhud=1" % n, wait_until="load", timeout=45000)
            if rnd == 0 and n == "mip6":
                print("ADAPTER", pg.evaluate("async()=>{const a=await navigator.gpu.requestAdapter();return a?a.info.vendor+' / '+a.info.architecture:'none'}"), flush=True)
            for _ in range(80):
                if pg.evaluate("()=>!!(window.Module&&window.Module.calledRun)"): break
                time.sleep(.1)
            pg.evaluate("()=>{window.runSwf&&window.runSwf()}")
            time.sleep(5)
            r = pg.evaluate("()=>{const S=window.__swfPerf;if(!S)return null;let c=[],q=[];S.cpu.forEach((v,i)=>{if(!S.bad[i]){c.push(v);q.push(S.rp[i])}});return {n:c.length,cpu:c,rp:q,frames:S.frames}}")
            c = sorted(r["cpu"]) if r and r["cpu"] else [0]
            out.setdefault(n, []).append(c[len(c)//2])
            print(rnd, n, "frames", r and r["frames"], "clean", len(c), "mean %.2f p50 %.2f p95 %.2f present %.2f" % (sum(c)/len(c), c[len(c)//2], c[int(len(c)*.95)], sum(r["rp"])/max(1,len(r["rp"])) if r else 0), flush=True)
            pg.close()
    b.close()
print({k: ["%.2f" % x for x in v] for k, v in out.items()})
