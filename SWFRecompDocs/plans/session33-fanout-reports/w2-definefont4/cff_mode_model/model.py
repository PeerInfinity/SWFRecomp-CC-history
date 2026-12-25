#!/usr/bin/env python3
"""renderingMode="cff" against a model: FreeType's (Adobe's) CFF hinter, pens on quarter pixels,
8-bit coverage, one contrast curve. Offline measurement only; the product links no FreeType.

usage: model.py CAPTURE.png      (output.fp32-lnx.png of textline_shaping; needs numpy, pillow, freetype-py)
"""
import ctypes
import math
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import freetype as ft
import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'textline_shaping'))
import create_test_swf as probe  # noqa: E402

SIZE, TEXT = 30, probe.TEXT
LIGATURES = {'none': {}, 'common': {'ffi': 30, 'fi': 43, 'fl': 44, 'ff': 29},
             'uncommon': {'ffi': 30, 'fi': 43, 'fl': 44, 'ff': 29, 'tt': 53}}
LINES = {1: 'common', 3: 'common', 4: 'none', 5: 'none', 6: 'uncommon', 7: 'uncommon'}  # the unkerned lines

img = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
tmp = tempfile.NamedTemporaryFile(suffix='.otf')
tmp.write(probe.exo)
tmp.flush()
face = ft.Face(tmp.name)
face.set_char_size(SIZE * 64, 0, 72, 72)


def line(level, quant, flags):
    out, pen, j = np.zeros((38, 400), int), 10.0, 0
    while j < len(TEXT):
        n, gid = 1, face.get_char_index(TEXT[j])
        for s in sorted(LIGATURES[level], key=len, reverse=True):
            if TEXT.startswith(s, j):
                n, gid = len(s), LIGATURES[level][s]
                break
        face.load_glyph(gid, flags | ft.FT_LOAD_NO_BITMAP)
        adv = face.glyph.linearHoriAdvance / 65536
        x = math.floor(pen * quant + .5) / quant
        ft.FT_Outline_Translate(ctypes.byref(face.glyph.outline._FT_Outline), round((x - int(x)) * 64), 0)
        ft.FT_Render_Glyph(face.glyph._FT_GlyphSlot, ft.FT_RENDER_MODE_NORMAL)
        b, top, left = face.glyph.bitmap, 30 - face.glyph.bitmap_top, int(x) + face.glyph.bitmap_left
        if b.width:
            a = np.array(b.buffer).reshape(b.rows, b.pitch)[:, :b.width]
            out[top:top + b.rows, left:left + b.width] = np.maximum(out[top:top + b.rows, left:left + b.width], a)
        pen += adv
        j += n
    return out[8:36]


for name, flags in (('hinted', ft.FT_LOAD_DEFAULT), ('unhinted', ft.FT_LOAD_NO_HINTING)):
    for quant in (1, 2, 4, 8, 64):
        seen = defaultdict(Counter)
        for row, level in LINES.items():
            for a, b in zip(line(level, quant, flags).ravel(), 255 - img[30 * row + 8:30 * row + 36, :, 0].ravel()):
                if a or b:
                    seen[int(a)][int(b)] += 1
        curve = {a: c.most_common(1)[0][0] for a, c in seen.items()}
        err = [abs(b - curve[a]) for a, c in seen.items() for b, n in c.items() for _ in range(n)]
        print(f'{name:9} pens 1/{quant:<3} inked px {len(err)}, off by >2: {sum(e > 2 for e in err)},'
              f' >8: {sum(e > 8 for e in err)}, >32: {sum(e > 32 for e in err)}')
        if name == 'hinted' and quant == 4:
            print('   curve (coverage: level):', {a: curve[a] for a in sorted(curve)[::12]})
# draw(): the coverage of the first bitmap line against the same line on the stage
bg = 223
bmp = (1 - img[368:396, :, 2] / bg) * 255
print('draw() against the stage, largest difference in coverage:', abs(bmp - (255 - img[8:36, :, 2])).max())
