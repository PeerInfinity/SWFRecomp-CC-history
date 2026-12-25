#!/usr/bin/env python3
"""Writes the probe movies of w5-version-edges beside this file: <name>/{test.swf,test.toml,output.txt}.

usage: python3 gen.py

One scene, 400 x 300 px, for every version and VM; <vm>_v<version>_<script|plain>. script: the movie sets
quality LOW in its own frame 1; plain: it sets none.
row 1  slanted fills whose edges cross rows at exactly half a px (slopes 1/2, 3/2, 5/2, both ways), and
       slopes of sixths and tenths, where a tie is one only if the slope is not cut to 16.16
row 2  hairlines and thick lines on the same slopes; curved strokes 1, 3 and 9 px wide
row 3  curved fills; the fills of row 1 at a place of .5 px
row 4  the gradient line of regression/avm1_gradient_after_bitmap (DefineShape4)
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / 'ruffle-tests/tests/swfs/regression/_lib'))
import abcasm  # noqa: E402
import avm1asm as a1  # noqa: E402
import child_shapes as cs  # noqa: E402
import fill_paints as fp  # noqa: E402

W, H = 400, 300
PLAIN = [(5, 'avm1'), (6, 'avm1'), (8, 'avm1'), (9, 'avm1'), (15, 'avm1'), (9, 'avm2'), (15, 'avm2'),
         (7, 'avm1'), (10, 'avm1'), (11, 'avm1'), (12, 'avm1'), (13, 'avm1'), (14, 'avm1')]   # for the borders


def px(*p):
    return tuple(round(20 * v) for v in p)


def scene():
    out, d = b'', 1
    slopes = [(10, 20), (30, 20), (50, 20), (-30, 20), (25, 30), (-35, 30), (9, 30), (-21, 30)]

    def put(cid, x, y):
        nonlocal out, d
        out += cs.place(d, cid, cs.matrix(1, 0, 0, 1, *px(x, y)))
        d += 1
    x = 40
    for i, (dx, dy) in enumerate(slopes):
        out += cs.shape(1 + i, [(1, 0, [px(0, 0), px(12, 0), px(12 + dx, dy), px(dx, dy), px(0, 0)])],
                        [cs.solid(200, 0, 40)])
        out += cs.shape(21 + i, [(0, 1, [px(0, 0), px(dx, dy)])], lines=[(20 if i % 2 else 100, (0, 0, 0))])
        put(1 + i, x, 10)
        put(21 + i, x, 70)
        put(1 + i, x + .5, 170.5)
        x += 46
    curves = [[px(0, 0), px(20, 3, 31, 27)], [px(0, 30), px(5, -9, 36, 11)], [px(0, 0), px(44, 14, 2, 30)]]
    x = 20
    for i, w in enumerate((20, 60, 180)):
        for j, c in enumerate(curves):
            cid = 41 + 3 * i + j
            out += cs.shape(cid, [(0, 1, c)], lines=[(w, (0, 90, 60))])
            put(cid, x, 120)
            x += 42
    x = 20
    for j, c in enumerate(curves):
        out += cs.shape(61 + j, [(1, 0, c + [c[0]])], [cs.solid(0, 60, 220)])
        put(61 + j, x, 220)
        x += 50
    line = struct.pack('<H', 300) + b'\x08\x00' + fp.ramp(0x10, (.035, 0, 0, .035, 600, 600), fp.RED_BLUE)
    out += fp.shape4(70, [(0, 0, 1, [(200, 1000), (600, 200), (1000, 1000)])], lines=[line], pad=200)
    put(70, 200, 220)
    return out


def main():
    for version, vm in PLAIN:
        for script in (1, 0):
            name = f'{vm}_v{version:02d}_' + ('script' if script else 'plain')
            out = HERE / name
            out.mkdir(exist_ok=True)
            if vm == 'avm1':
                code = a1.STOP + b'\0'
                if script:   # SetProperty(_root, 19 = _quality, "LOW"): SWF 4 opcodes
                    code = a1.push('_root', 19, 'LOW') + b'\x23' + code
                tags, attrs = scene() + cs.tag(12, a1.trace_str('drawn') + code), b''
                if version >= 8:
                    attrs = cs.tag(69, struct.pack('<I', 0))
            else:
                attrs = cs.tag(69, struct.pack('<I', 8))
                m = abcasm.Movie(version=version, base='flash.display.MovieClip', name='Test')
                c = m.iinit
                if script:
                    # stage is null in the capture wrapper
                    c.get(0).op('getproperty', 'stage').push(None).op('ifeq', 'none')
                    c.get(0).op('getproperty', 'stage').push('low').op('setproperty', 'quality').at('none')
                c.trace('drawn')
                tags = scene() + cs.tag(82, struct.pack('<I', 1) + b'\0' + m.abc())
                tags += cs.tag(76, struct.pack('<HH', 1, 0) + b'Test\0')
            b = a1.stage_rect(W, H) + struct.pack('<HH', 24 << 8, 1) + attrs + cs.tag(9, b'\xff' * 3)
            b += tags + cs.tag(1, b'') + cs.tag(0, b'')
            (out / 'test.swf').write_bytes(b'FWS' + bytes([version]) + struct.pack('<I', len(b) + 8) + b)
            (out / 'output.txt').write_text('drawn\n')
            (out / 'test.toml').write_text(
                'num_frames = 5\n\n[image_comparisons.output]\ntolerance = 0\nmax_outliers = 0\n\n'
                '[player_options]\nwith_renderer = { optional = false, sample_count = 1, quality = "low" }\n')


if __name__ == '__main__':
    main()
