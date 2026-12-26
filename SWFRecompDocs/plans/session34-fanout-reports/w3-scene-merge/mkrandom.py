"""mkrandom.py OUTDIR SEEDS: 12 frames, 320 x 240, about 26 objects that overlap: shapes, blended LAYERs with a child in some mode, cached clips, filters,
masks, a gradient, text. In each frame 0 to 3 objects change: move, alpha, tint, mode, cacheAsBitmap, filter, gone, new. Seeds ending in 0 to 6: no filters and
no gradients at all; 7 to 9: everything. Needs REPO."""
import os, random, struct, sys
sys.dont_write_bytecode = True
OUT, SEEDS = sys.argv[1], int(sys.argv[2]); sys.argv = sys.argv[:2]
import mkchange as mc
from mkchange import g, put, alpha, cxform, tag, a1, again, glow, blur, abcasm, KINDS, GROUNDS
N = 12
def movie(seed):
    r = random.Random(seed); rich = seed % 10 > 6; m = g.Movie(320, 240)
    kinds = ['one', 'overlap', 'nested', 'translucent'] + (['text', 'bitmap', 'ramp'] if rich else [])
    pick = []
    for i in range(14):
        k = m.sprite(KINDS[r.choice(kinds)]); mode = r.choice((11, 12, 9, 10, 14, 3, 2, 8, 0))
        inner = put(3, k, blend=mode, cx=r.choice((None, alpha(128), alpha(200, -60))), cab=r.random() < .2, filt=blur(3) if rich and r.random() < .2 else b'')
        if r.random() < .2: inner = put(3, g.MASK, clip=5) + put(4, k, blend=mode)
        pick.append((m.sprite(GROUNDS + inner), r.choice((2, 2, 2, 3, 0, 14))))
    pick += [(c, 0) for c in (g.A, g.B, g.C, g.TA, g.TB)] * 3
    if r.random() < .5:   # a clip with a timeline of its own
        f = [put(1, g.A) + put(2, g.B)] + [again(2, xy=(q, -q)) for q in range(1, 6)]
        pick += [(mc.film(m, f), r.choice((0, 2, 11)))] * 2
    live = {}
    def new(d):
        cid, mode = r.choice(pick); x, y = r.randrange(0, 285), r.randrange(0, 205); live[d] = [cid, x, y, mode]
        cab, fl = r.random() < .15, (glow(1) if rich and r.random() < .1 else b'')
        return put(d, cid, x, y, blend=mode, cab=cab, filt=fl, cx=alpha(160) if r.random() < .2 else None)
    fr = [m.stage + b''.join(new(d) for d in r.sample(range(20, 60), 26))]
    movers = r.sample(sorted(live), 2)
    for f in range(1, N):
        t = b''
        for d in {*(movers if r.random() < .7 else ()), *r.sample(sorted(live), r.choice((0, 0, 1, 1, 2)))}:
            if d not in live: continue
            w = r.random(); o = live[d]
            if d in movers or w < .3: o[1] += r.randrange(-6, 7); o[2] += r.randrange(-6, 7); t += again(d, xy=(o[1] + r.random(), o[2] + r.random()))
            elif w < .45: t += again(d, cx=alpha(r.randrange(20, 256)))
            elif w < .55: t += again(d, cx=cxform((256, 128, 256, 200), (0, r.randrange(90), 0, 0)))
            elif w < .65 and o[0] > 23: t += again(d, blend=r.choice((2, 3, 9, 14, 11)))
            elif w < .72 and o[0] > 23: t += again(d, cab=r.randrange(2))
            elif w < .78 and rich: t += again(d, filt=glow(r.random() * 2))
            elif w < .9: t += tag(28, struct.pack('<H', d)); del live[d]
            else:
                q = r.choice([e for e in range(20, 60) if e not in live]); t += new(q)
        fr.append(t)
    vm = 1 + seed % 2; s = b''
    if vm == 2:
        a = abcasm.Movie(version=13, base='flash.display.MovieClip', name='Test', sealed=False); a.iinit.trace('drawn')
        s = tag(82, struct.pack('<I', 1) + b'\0' + a.abc()) + tag(76, struct.pack('<HH', 1, 0) + b'Test\0')
    b = a1.stage_rect(320, 240) + struct.pack('<HH', 24 << 8, N) + tag(69, struct.pack('<I', 8 if vm == 2 else 0)) + tag(9, b'\xff' * 3) + m.t + s
    b += b''.join(f + tag(1, b'') for f in fr) + tag(0, b''); p = f'{OUT}/s{seed:03}'; os.makedirs(p, exist_ok=True)
    open(p + '/test.swf', 'wb').write(b'FWS' + bytes([13]) + struct.pack('<I', len(b) + 8) + b)
    open(p + '/output.txt', 'w').write('')
    open(p + '/test.toml', 'w').write(f'num_ticks = {N}\n\n' + ''.join(f'[image_comparisons.f{i}]\ntolerance = 0\ntrigger = {i}\n\n' for i in range(1, N + 1)) + '[player_options]\nwith_renderer = { optional = false, quality = "high" }\n')
for s in range(SEEDS): movie(s)
