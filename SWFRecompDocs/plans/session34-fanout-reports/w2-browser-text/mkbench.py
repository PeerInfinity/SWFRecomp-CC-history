import sys, os, struct, random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)), '../w1-browser-exact')); sys.dont_write_bytecode=True
import scan_bench as sb, make_movies as mm
from scan_bench import tag, matrix, swf, line, font
def adv(frames=100,n=20):
    """scan_text_20 as "advanced" text: grid fit pixel, or subpixel for every second line"""
    rng = random.Random(35)
    t = tag(9, b'\xff\xff\xff') + font(1, rng)
    for c in range(n):
        t += line(c + 2, 1, rng, 12 + c, 62, 24)
        t += tag(74, struct.pack('<HBffB', c + 2, 1 << 6 | (1 + c % 2) << 3, 0.0, 0.0, 0))
    obj = [(rng.uniform(10, 300), rng.uniform(40, 440), rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.02, 0.02) if i % 3 == 0 else 0.0) for i in range(n)]
    for f in range(frames):
        for i, (x, y, vx, vy, w) in enumerate(obj):
            m = matrix(round((x + vx * f) * 20), round((y + vy * f) * 20), w * f)
            t += tag(26, (b'\x06' + struct.pack('<HH', i + 1, i + 2) if f == 0 else b'\x05' + struct.pack('<H', i + 1)) + m)
        t += tag(1, b'')
    return swf(t, frames)
M = dict(scan_moving_300=sb.moving(300), scan_gradient_300=sb.moving(300, gradient=True), scan_text_20=sb.text(), scan_static_20=sb.static(), scan_advanced_20=adv(),
 exact_static_blend_50=mm.blended(50,(3,4,2),still=True), exact_blend_50=mm.blended(50,(3,4,2)), exact_translucent_300=mm.translucent(300), exact_cached_50=mm.blended(50,(0,),cached=True))
v = lambda d, n: d[:3] + bytes([n]) + d[4:]
for k in ('scan_moving_300','scan_text_20','scan_gradient_300'): M[k + '_v13'] = v(M[k], 13)
if __name__ == '__main__':
    o = sys.argv[1]
    for k, d in M.items():
        for fr, suf in ((15, ''), (60, '_60')):
            if suf and not k.startswith('scan_'): continue
            p = f'{o}/{k}{suf}'; os.makedirs(p, exist_ok=True)
            open(p + '/test.swf','wb').write(d); open(p + '/output.txt','w').write('')
            open(p + '/test.toml','w').write(f'num_frames = {fr}\n\n[image_comparisons.output]\ntolerance = 0\nmax_outliers = 0\n')
