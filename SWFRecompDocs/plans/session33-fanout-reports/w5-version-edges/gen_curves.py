#!/usr/bin/env python3
"""Writes curves_avm1/, curves_avm2/, curves_avm2_script/ (240 curved fills, 800 x 600 px) and
strips_avm1_h<height>/ and strips_avm2_h200/ (the first rows of the same, 800 px wide) beside this file.

usage: python3 gen_curves.py

Each fill lies between a vertical line on its left and ONE quadratic that only goes down, on whole px, so at
LOW every row of the picture tells where Flash's curve stepper is (regression/lowq_curve_probe asked this of
an AVM2 root). Heights 3 to 57 px, widths up to 40 px, control points from a fixed random sequence.
The AVM2 movie is the control: ours is expected to be exact there. _script and strips_avm2 set LOW themselves.
strips_*: into how many strips does Flash cut a stage of this height? A strip enters a curve anew.
"""
import random
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / 'ruffle-tests/tests/swfs/regression/_lib'))
import abcasm  # noqa: E402
import avm1asm as a1  # noqa: E402
import child_shapes as cs  # noqa: E402


def curves():
    r = random.Random(33)
    for i in range(240):
        h, w = r.randint(3, 57), r.randint(-20, 20)
        yield i % 20 * 40, i // 20 * 50 - 0, h if h < 49 else 48, w, r.randint(-20, 20), r.randint(0, min(h, 48))


def scene(height=600):
    paths = []
    for x, y, h, w, cx, cy in curves():
        if y + 50 > height:
            break
        a, b = (x + 20) * 20, y * 20
        paths.append((1, 0, [((x + 1) * 20, b), (a, b), (a + cx * 20, b + cy * 20, a + w * 20, b + h * 20),
                             ((x + 1) * 20, b + h * 20), ((x + 1) * 20, b)]))
    out = b''
    for i in range(len(paths) // 20):   # one shape a row
        out += cs.shape(i + 1, paths[20 * i:20 * i + 20], [cs.solid(0, 0, 0)])
        out += cs.place(i + 1, i + 1, cs.matrix(1, 0, 0, 1, 0, 0))
    return out


def main():
    movies = [('curves_avm1', 1, 600, 0), ('curves_avm2', 2, 600, 0), ('curves_avm2_script', 2, 600, 1),
              ('strips_avm2_h200', 2, 200, 1)]
    movies += [(f'strips_avm1_h{h}', 1, h, 0) for h in (150, 200, 250, 300, 400)]
    for name, vm, height, script in movies:
        version = 8 if vm == 1 else 15
        out = HERE / name
        out.mkdir(exist_ok=True)
        if vm == 1:
            attrs, tags = b'', scene(height) + cs.tag(12, a1.trace_str('drawn') + a1.STOP + b'\0')
        else:
            m = abcasm.Movie(version=version, base='flash.display.MovieClip', name='Test')
            c = m.iinit
            if script:
                c.get(0).op('getproperty', 'stage').push(None).op('ifeq', 'none')
                c.get(0).op('getproperty', 'stage').push('low').op('setproperty', 'quality').at('none')
            c.trace('drawn')
            attrs = cs.tag(69, struct.pack('<I', 8))
            tags = scene(height) + cs.tag(82, struct.pack('<I', 1) + b'\0' + m.abc())
            tags += cs.tag(76, struct.pack('<HH', 1, 0) + b'Test\0')
        b = a1.stage_rect(800, height) + struct.pack('<HH', 24 << 8, 1) + attrs + cs.tag(9, b'\xff' * 3)
        b += tags + cs.tag(1, b'') + cs.tag(0, b'')
        (out / 'test.swf').write_bytes(b'FWS' + bytes([version]) + struct.pack('<I', len(b) + 8) + b)
        (out / 'output.txt').write_text('drawn\n')
        (out / 'test.toml').write_text(
            'num_frames = 5\n\n[image_comparisons.output]\ntolerance = 0\nmax_outliers = 0\n\n'
            '[player_options]\nwith_renderer = { optional = false, sample_count = 1, quality = "low" }\n')


if __name__ == '__main__':
    main()
