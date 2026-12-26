#!/usr/bin/env python3
"""Probes of w3-text-edges.   make_probes.py <repo root> <output dir>     (text_probe_base.py = make_probes.py of w2-text-colour)

field_<vm>_{low,high}: where a field cuts its letters. Text colour red, border blue, ground white, stage pale green.
  The letter "A" is a block that reaches 8 px past a 40 x 24 px field on every side, "B" one that reaches 6 px past a 24 x 14 px
  field: what is seen of it is the cut itself. "I" and "J" are bars (J goes below the base line). Cells 64 x 44 px.
  0 no border, field at (0,0) (.25,0) (.5,0) (.75,0) (0,.25) (0,.5) (0,.75) (.5,.5) px    1 the same with border and ground
  2 the same, border without ground         3 no border, the same fractions added to the size       4 row 3 with border and ground
  5 "advanced" text, row 0                  6 "advanced" text, row 1
  7 three lines "JI" "IJ" "JJ", field height 14, 18, .. 42 px, no border       8 the same with border and ground
  9 row 8 with scroll = 2                   10 a long line, border; hscroll 0, 1, 2, 5, 8, 11, 20, 60
  11 autoSize left, center, right with "A"; then "J" left, center, right; then "A" left and "J" left, all without a border
  12 "B" and border, matrix: 1.5, .5, 1.5 in x, 1.5 in y, 90 deg, 30 deg, skewed, mirrored in x       13 the same without border
  14 "B" and border: alpha 141/256; in a sprite; in a sprite with cacheAsBitmap; cacheAsBitmap; glow; LAYER; in a mask; in a mask, no border
  15 "B", border, a tag whose bounds do not start at 0: (-3,-2) (3,2) (-3.25,-2.25) (.5,.5) px, then the same without border
  16 "B", border, field 0 to 7 px wide      17 "B", border, field 0 to 7 px high
  18 "A" over the edge, aligned left, right, center, justified, then with left margin 5 px, right margin 5 px, indent 5 px, leading 5 px
clipbox_<vm>_{low,high}: clip_* on a box as large as the stage, so that all of it is repainted (in field_* and clip_* letters outside
  all boxes are missing), with block letters that are valid in the "advanced" font too
edges_<vm>_{low,high}: field_* on such a box, with block letters that are valid in the "advanced" font too, and three more rows:
  19 "B" with cacheAsBitmap: no border; no border at .25, .5; border at .25, .5, .75; no border and glow; "advanced" with border
  20 an input field (all others are read only), "AIIII" (28.1 px), 25, 28, 28.5, 32, 34, 36, 38, 40 px between its gutters
  21 "B" in a sprite: sprite cacheAsBitmap, no border; border; sprite with glow; sprite scaled 1.5 and cached; sprite LAYER; the field turned 30
    and cached; the sprite with alpha and cached; "advanced" in a cached sprite
static_<vm>_<when>_{low,high}: DefineText with letters "IVVI" and bounds that do not hold them. Cells 64 x 34 px. Columns: exact;
  left, right, top, bottom side 6 px too far in; all four; 6.25, 6.5, 6.75 px (all four); empty (0 0 0 0); beside the letters; far too large
  0 plain   1 in a sprite   2 cacheAsBitmap   3 glow   4 LAYER   5 turned 30 deg   6 "advanced"   7 clipped by a mask   8 alpha 141/256
  9 in a button   10 a DefineShape (a block 30 x 18 px) with the same bounds   11 as mask of a box
  when: f1 = drawn in frame 1, one frame; f5 = placed in frame 5; move = placed in frame 1 at y - 3, moved in frame 5;
  over = placed in frame 1, a box laid over all of it in frame 3 and taken away in frame 5
dup_<vm>: id k is defined twice, row = kind of the first, column = kind of the second; both are drawn 24 x 16 px, the first red, the
  second blue, and k is placed. Kinds: shape, sprite, field, morph, button, text, font, bitmap, sound (the last three draw nothing).
  Row 9: a user of a font / bitmap defined twice: text between the definitions, text after both, field between, field after,
  shape filled with the bitmap between, after, the same with the second bitmap DefineBitsLossless2.
  Row 10: the second definition in frame 2 (kinds shape .. text), k placed in frame 1.   Row 11: the same, k placed in frame 2.
dup_<vm>_<kind>: row <kind> of dup alone, in case a pair stops the whole movie.
clip_<vm>_{low,high}: second round, when a field cuts its letters. Cells 64 x 44 px as in field_*. "A" is 5.625 px wide (advance) like every
  letter, a line 11.72 px high; "over" = "AIIIIIIII", wider than its field.
  0 two lines: "A" + 3, 6, 7 letters; 7 letters + "A"; "A" + 9 letters in a field with word wrap; the same without; "over"; 7 letters + "A", hscroll 3
  1 "AIIIII", field so wide that it is 1, .5, .25, .05 px too narrow, exact, .05, .25, .5 px too wide      2 the same, "advanced"
  3 "over" and border at the 8 fractions    4 the same, "advanced"
  5 "over" and border with the 8 matrices of field_* row 12     6 "over" centred, right, justified, left margin 5, right margin 5, indent 5;
    "AIII" with left margin 20, with right margin 20
  7 "AI" "JI" "JJ" "II", field so high that the second line is 1, .5, .25, .05 px too low, exact, .05, .25, .5 px free      8 the same, "advanced"
  9 row 7 with a leading of 4 px (exact = without the leading of the second line)   10 row 7 with scroll 2
"""
import math
import struct
import sys
import zlib
from pathlib import Path

import text_probe_base as b
from text_probe_base import a1, cs, tag

OUT = b.OUT
RED, BLUE = (220, 30, 40), (20, 60, 220)
FR = [(0, 0), (.25, 0), (.5, 0), (.75, 0), (0, .25), (0, .5), (0, .75), (.5, .5)]
SIZE = 240      # height of the letters, twips; 1024 units
ASC, DESC = 800, 200
ID1 = (1, 0, 0, 1)


def block(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def reach(w, h, over):
    """the block that goes `over` px past a field of w x h px whose first pen is at its gutter"""
    u = 1024 * 20 / SIZE
    top = 2 + ASC * SIZE / 1024 / 20
    return block(*(round(v * u) for v in (-over - 2, -over - top, w + over - 2, h + over - top)))


G = {'A': reach(40, 24, 8), 'B': reach(24, 14, 6), 'I': block(80, -720, 400, 0), 'J': block(80, -720, 400, 200)}
G['V'] = [(80, -720), (400, -720), (240, 0), (80, -720)]


def font(fid, k, glyphs=None, split=False):
    g = glyphs or G
    def edges(pts):   # an edge record holds 17 bits: cut long edges into quarters
        pts = [(x * k, y * k) for x, y in pts]
        if k == 1 or not split:
            return pts
        o = pts[:1]
        for (x, y), (u, v) in zip(pts, pts[1:]):
            o += [(x + (u - x) * i // 4, y + (v - y) * i // 4) for i in (1, 2, 3, 4)]
        return o
    sh = [cs.records([(1, 0, edges(g[c]))], 1, 0) for c in sorted(g)]
    d = struct.pack('<H', fid) + bytes([0x80 | 8 | 4, 1, 2]) + b'Sq' + struct.pack('<H', len(g))
    at = 4 * (len(g) + 1)
    for s in sh:
        d += struct.pack('<I', at)
        at += len(s)
    d += struct.pack('<I', at) + b''.join(sh) + b''.join(struct.pack('<H', ord(c)) for c in sorted(g))
    d += struct.pack('<3h', ASC * k, DESC * k, 0) + struct.pack('<h', 480 * k) * len(g)
    for c in sorted(g):
        xs, ys = [p[0] * k for p in g[c]], [p[1] * k for p in g[c]]
        d += cs.rect(min(xs), max(xs), min(ys), max(ys))
    return tag(48 if k == 1 else 75, d + struct.pack('<H', 0))


def csm(cid):
    return tag(74, struct.pack('<HBffB', cid, 1 << 6, 0.0, 0.0, 0))


def field(cid, s, w, h, border=True, fid=1, x0=0, y0=0, align=0, ml=0, mr=0, ind=0, lead=0, multi=False, color=RED, wrap=False, edit=False):
    r = [round(20 * v) for v in (x0, x0 + w, y0, y0 + h)]
    d = struct.pack('<H', cid) + cs.rect(*r)
    d += bytes([0x80 | (0 if edit else 8) | 4 | 1 | (0x20 if multi else 0) | (0x40 if wrap else 0), 0x20 | 0x10 | 1 | (8 if border else 0)]) + struct.pack('<HH', fid, SIZE)
    d += bytes(color) + b'\xff' + bytes([align]) + struct.pack('<HHHh', ml * 20, mr * 20, ind * 20, lead * 20) + b'\0' + s.encode() + b'\0'
    return tag(37, d) + (csm(cid) if fid == 2 else b'')


def text(cid, bounds, fid=1, color=RED, s='IVVI'):
    """IVVI at (0,0): letters 30.7 .. x -13.5 px .. 0; size 384 twips"""
    d = struct.pack('<H', cid) + cs.rect(*[round(20 * v) for v in bounds]) + cs.matrix(1, 0, 0, 1, 0, 0) + bytes([3, 10])
    d += bytes([0x80 | 8 | 4]) + struct.pack('<H', fid) + bytes(color) + struct.pack('<H', 512) + bytes([len(s)])
    bits = a1.Bits()
    for ch in s:
        bits.u('ABIJV'.index(ch), 3).s(160, 10)
    return tag(11, d + bits.bytes() + b'\0') + (csm(cid) if fid == 2 else b'')


def put(depth, cid, x=0, y=0, m=ID1, move=False, **k):
    """b.put with any linear part"""
    keep = cs.matrix
    try:
        cs.matrix = lambda _a, _b, _c, _d, tx, ty: keep(m[0], m[1], m[2], m[3], round(tx), round(ty))
        return b.put(depth, cid, x, y, move=move, **k)
    finally:
        cs.matrix = keep


def turn(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (c, s, -s, c)


GROUND = tag(9, bytes((225, 245, 225)))
ALPHA = ((256, 256, 256, 141), (0, 0, 0, 0))


class Page:
    def __init__(self):
        self.defs, self.frames, self.id, self.depth, self.set = b'', [b''], 100, 0, []

    def new(self, make, *a, **k):
        self.id += 1
        self.defs += make(self.id, *a, **k)
        return self.id

    def add(self, cid, x, y, frame=0, **k):
        self.depth += 1
        while len(self.frames) <= frame:
            self.frames.append(b'')
        if 'clip' in k:
            k['clip'] += self.depth
        self.frames[frame] += put(self.depth, cid, x, y, **k)
        return self.depth


def stage_box(p, w, h):
    p.add(p.new(b.box, (225, 245, 225), w, h), 0, 0)


def fields(more=False):
    p, cw, ch = Page(), 64, 44
    p.defs = font(1, 1) + font(2, 20, split=more)
    if more:
        stage_box(p, 12 + cw * 8, 10 + ch * 22)

    def at(row, col, cid, dx=0, dy=0, **k):
        return p.add(cid, 12 + cw * col + dx, 10 + ch * row + dy, **k)
    for c, (fx, fy) in enumerate(FR):
        at(0, c, p.new(field, 'A', 40, 24, False), fx, fy)
        at(1, c, p.new(field, 'A', 40, 24), fx, fy)
        at(2, c, p.new(field, 'A', 40, 24), fx, fy, name=f'g{c}')
        p.set.append((f'g{c}', 'background', 'background', False))
        at(3, c, p.new(field, 'A', 40 + fx, 24 + fy, False))
        at(4, c, p.new(field, 'A', 40 + fx, 24 + fy))
        at(5, c, p.new(field, 'A', 40, 24, False, 2), fx, fy)
        at(6, c, p.new(field, 'A', 40, 24, True, 2), fx, fy)
        for r, border in ((7, False), (8, True), (9, True)):
            at(r, c, p.new(field, 'JI\rIJ\rJJ', 40, 14 + 4 * c, border, multi=True), 0, -8, name=f's{c}' if r == 9 else None)
        p.set.append((f's{c}', 'scroll', 'scrollV', 2))
        at(10, c, p.new(field, 'IJVIJVIJVIJVIJV', 40, 18), name=f'h{c}')
        p.set.append((f'h{c}', 'hscroll', 'scrollH', (0, 1, 2, 5, 8, 11, 20, 60)[c]))
        at(11, c, p.new(field, 'AAAJJJAJ'[c], 40, 24, c < 6), name=f'a{c}')
        p.set.append((f'a{c}', 'autoSize', 'autoSize', ('left', 'center', 'right', 'left', 'center', 'right', 'left', 'left')[c]))
        m = [(1.5, 0, 0, 1.5), (.5, 0, 0, .5), (1.5, 0, 0, 1), (1, 0, 0, 1.5), turn(90), turn(30), (1, 0, .4, 1), (-1, 0, 0, 1)][c]
        off = {4: 22, 7: 24}.get(c, 4)
        at(12, c, p.new(field, 'B', 24, 14), off, 0, m=m)
        at(13, c, p.new(field, 'B', 24, 14, False), off, 0, m=m)
        f = p.new(field, 'B', 24, 14, c != 7)
        s = p.new(lambda i: b.sprite(i, put(1, f)))
        if c >= 6:
            at(14, c, p.new(b.box, (0, 0, 0), 48, 34), -8, -8, clip=1)
        at(14, c, s if c in (1, 2) else f, 4, 4, **[dict(c=ALPHA), {}, dict(cache=True), dict(cache=True), dict(filt=b.GLOW), dict(blend=2), {}, {}][c])
        o = [(-3, -2), (3, 2), (-3.25, -2.25), (.5, .5)][c % 4]
        at(15, c, p.new(field, 'B', 24, 14, c < 4, x0=o[0], y0=o[1]), 6, 6)
        at(16, c, p.new(field, 'B', c, 14), 6, 6)
        at(17, c, p.new(field, 'B', 24, c), 6, 6)
        k = [dict(), dict(align=1), dict(align=2), dict(align=3), dict(ml=5), dict(mr=5), dict(ind=5), dict(lead=5)][c]
        at(18, c, p.new(field, 'A', 40, 24, **k))
        if not more:
            continue
        q = p.new(field, 'B', 24, 14, c in (3, 4, 5, 7), 2 if c == 7 else 1)
        at(19, c, q, 6 + (0, .25, .5, .25, .5, .75, 0, 0)[c], 6 + (0, .25, .5, .25, .5, .75, 0, 0)[c], **(dict(filt=b.GLOW) if c == 6 else dict(cache=True)))
        at(20, c, p.new(field, 'AIIII', 4 + (25, 28, 28.5, 32, 34, 36, 38, 40)[c], 24, edit=True))
        q = p.new(field, 'B', 24, 14, c != 0, 2 if c == 7 else 1)
        s = p.new(lambda i: b.sprite(i, put(1, q)))
        at(21, c, q if c == 5 else s, 10, 4, **[dict(cache=True), dict(cache=True), dict(filt=b.GLOW), dict(cache=True, m=(1.5, 0, 0, 1.5)), dict(blend=2),
                                                dict(cache=True, m=turn(30)), dict(cache=True, c=ALPHA), dict(cache=True)][c])
    return p, 12 + cw * 8, 10 + ch * (22 if more else 19)


def clips(box=False):
    p, cw, ch = Page(), 64, 44
    p.defs = font(1, 1) + font(2, 20, split=box)
    if box:
        stage_box(p, 12 + cw * 8, 10 + ch * 11)
    adv, line = 480 * SIZE / 1024 / 20, 1000 * SIZE / 1024 / 20
    off = (-1, -.5, -.25, -.05, 0, .05, .25, .5)
    over = 'A' + 'I' * 8

    def at(row, col, cid, dx=0, dy=0, **k):
        p.add(cid, 12 + cw * col + dx, 10 + ch * row + dy, **k)
    for c, (fx, fy) in enumerate(FR):
        two = ['A\r' + 'I' * 3, 'A\r' + 'I' * 6, 'A\r' + 'I' * 7, 'I' * 7 + '\rA', 'A' + 'I' * 9, 'A' + 'I' * 9, over, 'I' * 7 + '\rA'][c]
        at(0, c, p.new(field, two, 40, 30, multi=True, wrap=c == 4), name=f'h{c}' if c == 7 else None)
        w = 4 + 6 * adv + off[c]
        at(1, c, p.new(field, 'AIIIII', w, 24))
        at(2, c, p.new(field, 'AIIIII', w, 24, fid=2))
        at(3, c, p.new(field, over, 40, 24), fx, fy)
        at(4, c, p.new(field, over, 40, 24, fid=2), fx, fy)
        m = [(1.5, 0, 0, 1.5), (.5, 0, 0, .5), (1.5, 0, 0, 1), (1, 0, 0, 1.5), turn(90), turn(30), (1, 0, .4, 1), (-1, 0, 0, 1)][c]
        at(5, c, p.new(field, 'BIIIIII', 24, 14), {4: 22, 7: 24}.get(c, 4), 0, m=m)
        k = [dict(align=1), dict(align=2), dict(align=3), dict(ml=5), dict(mr=5), dict(ind=5), dict(ml=20), dict(mr=20)][c]
        at(6, c, p.new(field, over if c < 6 else 'AIII', 40, 24, **k))
        four = 'AI\rJI\rJJ\rII'
        h = 4 + 2 * line + off[c]
        at(7, c, p.new(field, four, 40, h, multi=True))
        at(8, c, p.new(field, four, 40, h, multi=True, fid=2))
        at(9, c, p.new(field, four, 40, h + 4, multi=True, lead=4))
        at(10, c, p.new(field, four, 40, h, multi=True), name=f's{c}')
        p.set.append((f's{c}', 'scroll', 'scrollV', 2))
    p.set.append(('h7', 'hscroll', 'scrollH', 3))
    return p, 12 + cw * 8, 10 + ch * 11


L, R, T, B = 1, 31, -18, 0     # of IVVI: I ends at 10 px, the letters stand 8 px apart


def cuts():
    v = [(L, R, T, B), (L + 6, R, T, B), (L, R - 6, T, B), (L, R, T + 6, B), (L, R, T, B - 6)]
    v += [(L + d, R - d, T + d, B - d) for d in (6, 6.25, 6.5, 6.75)]
    return v + [(0, 0, 0, 0), (R + 5, R + 15, T, B), (-300, 300, -300, 300)]


def statics(when):
    p, cw, ch = Page(), 64, 34
    p.defs = font(1, 1) + font(2, 20) + b.box(50, (0, 0, 0), 34, 26) + b.box(51, (90, 90, 90), 40, 26) + b.box(52, (80, 80, 200), cw * 12 + 10, ch * 12 + 10)
    for c, q in enumerate(cuts()):
        plain, adv = p.new(text, q), p.new(text, q, 2)

        def sh(i):
            keep = cs.bounds
            cs.bounds = lambda *_a, **_k: cs.rect(*[round(20 * v) for v in q])
            try:
                return cs.shape(i, [(1, 0, [(x * 20, y * 20) for x, y in block(L, T, R, B)])], [cs.solid(*RED)])
            finally:
                cs.bounds = keep
        shape = p.new(sh)
        inside = p.new(lambda i: b.sprite(i, put(1, plain)))
        ident = b.cx(((256,) * 4, (0,) * 4))
        rec = b''.join(bytes([st]) + struct.pack('<HH', cid, 1) + cs.matrix(1, 0, 0, 1, 0, 0) + ident for st, cid in ((1, plain), (8, 50))) + b'\0'
        button = p.new(lambda i: tag(34, struct.pack('<HBH', i, 0, 0) + rec))
        for r in range(12):
            x, y = 14 + cw * c, 26 + ch * r
            cid = {1: inside, 6: adv, 9: button, 10: shape}.get(r, plain)
            k = {2: dict(cache=True), 3: dict(filt=b.GLOW), 4: dict(blend=2), 5: dict(m=turn(30)), 8: dict(c=ALPHA), 11: dict(clip=1)}.get(r, {})
            if r == 7:
                p.add(50, x, y - 21, clip=1)
            if when == 'f5':
                p.add(cid, x, y, 4, **k)
            elif when == 'move':
                d = p.add(cid, x, y - 3, **k)
                while len(p.frames) < 5:
                    p.frames.append(b'')
                p.frames[4] += put(d, 0, x, y, m=k.get('m', ID1), move=True)
            else:
                p.add(cid, x, y, **k)
            if r == 11:
                p.add(51, x - 4, y - 22)
    if when == 'over':
        d = p.add(52, 0, 0, 2)
        p.frames += [b'', tag(28, struct.pack('<H', d))]
    return p, 10 + cw * 12, 10 + ch * 12


KINDS = ['shape', 'sprite', 'field', 'morph', 'button', 'text', 'font', 'bitmap', 'sound']


def quad(cid, rgb, w=24, h=16):
    return b.box(cid, rgb, w, h)


def morph(cid, rgb):
    col = b'\0' + (bytes(rgb) + b'\xff') * 2
    start = cs.records([(1, 0, [(20 * x, 20 * y) for x, y in block(0, 0, 24, 16)])], 1, 0, side=0)   # Flash crashes on a morph that uses only FillStyle1
    end = cs.records([(0, 0, [(20 * x, 20 * y) for x, y in block(0, 0, 24, 16)])], 0, 0)
    body = b'\x01' + col + b'\0' + start
    r = cs.rect(0, 480, 0, 320)
    return tag(46, struct.pack('<H', cid) + r + r + struct.pack('<I', len(body)) + body + end)


def bitmap(cid, rgb, two=False):
    px = (b'\xff' + bytes(rgb)) * 64
    return tag(36 if two else 20, struct.pack('<HBHH', cid, 5, 8, 8) + zlib.compress(px))


def filled(cid, bid):
    fill = b'\x43' + struct.pack('<H', bid) + cs.matrix(60, 0, 0, 40, 0, 0)
    return cs.shape(cid, [(1, 0, [(20 * x, 20 * y) for x, y in block(0, 0, 24, 16)])], [fill])


def tall(top):
    return {'I': block(0, top, 960, 0)}


def small_font(cid, n):
    """the first: a block 24 x 16 px at size 512; the second half as high"""
    return font(cid, 1, tall(-640 if n == 0 else -320))


def small_text(cid, rgb, fid=30):
    d = struct.pack('<H', cid) + cs.rect(0, 480, 0, 320) + cs.matrix(1, 0, 0, 1, 0, 320) + bytes([1, 10])
    d += bytes([0x80 | 8 | 4]) + struct.pack('<H', fid) + bytes(rgb) + struct.pack('<H', 512) + b'\x01' + a1.Bits().u(0, 1).s(480, 10).bytes()
    return tag(11, d + b'\0')


def small_field(cid, rgb, fid=30):
    d = struct.pack('<H', cid) + cs.rect(0, 480, 0, 320) + bytes([0x80 | 8 | 4 | 1, 0x10 | 8 | 1]) + struct.pack('<HH', fid, 256) + bytes(rgb) + b'\xffI\0'.replace(b'I', b'\0I')
    return tag(37, d)


def make(kind, cid, n):
    rgb = (RED, BLUE)[n]
    if kind == 'shape':
        return quad(cid, rgb)
    if kind == 'sprite':
        return b.sprite(cid, put(1, 21 + n))
    if kind == 'field':
        return small_field(cid, rgb)
    if kind == 'morph':
        return morph(cid, rgb)
    if kind == 'button':
        r = b'\x09' + struct.pack('<HH', 21 + n, 1) + cs.matrix(1, 0, 0, 1, 0, 0) + b.cx(((256,) * 4, (0,) * 4)) + b'\0'
        return tag(34, struct.pack('<HBH', cid, 0, 0) + r)
    if kind == 'text':
        return small_text(cid, rgb)
    if kind == 'font':
        return small_font(cid, n)
    if kind == 'bitmap':
        return bitmap(cid, rgb)
    return tag(14, struct.pack('<HBI', cid, 0x32 if n else 0x30, 4) + bytes([0, 128, 0, 128][:4]) * (1 + n))


def dup(rows):
    p, cw, ch = Page(), 34, 24
    p.defs = quad(21, RED) + quad(22, BLUE) + font(30, 1, tall(-640))
    for i, r in enumerate(rows):
        y = 5 + ch * i
        if r < 9:
            for c in range(9):
                p.id += 1
                p.defs += make(KINDS[r], p.id, 0) + make(KINDS[c], p.id, 1)
                p.add(p.id, 5 + cw * c, y)
        elif r == 9:
            for c in range(7):
                p.id += 3
                k, u1 = p.id, p.id + 1
                first, second = (small_font(k, 0), small_font(k, 1)) if c < 4 else (bitmap(k, RED), bitmap(k, BLUE, c == 6))
                user = [small_text, small_field][c // 2](u1, RED, k) if c < 4 else filled(u1, k)
                p.defs += first + (second + user if c in (1, 3, 5) else user + second)
                p.add(u1, 5 + cw * c, y)
            p.id += 3
        else:
            for c in range(6):
                p.id += 1
                p.defs += make(KINDS[c], p.id, 0)
                while len(p.frames) < 2:
                    p.frames.append(b'')
                if r == 10:
                    p.add(p.id, 5 + cw * c, y)
                p.frames[1] += make(KINDS[c], p.id, 1)
                if r == 11:
                    p.add(p.id, 5 + cw * c, y, 1)
    return p, 5 + cw * 9, 5 + ch * len(rows)


def script1(todo):
    return b''.join(a1.set_member(a1.get_path('_root', n), k1, v) for n, k1, _, v in todo)


def script2(g, todo):
    for n, _, k2, v in todo:
        g.get(0).push(n).op('callproperty', 'getChildByName', 1).op('coerce_a').push(v).op('setproperty', k2)


def write(name, page, vm, v, low):
    p, w, h = page
    d = OUT / name
    ground = b.tag(9, b'\xff' * 3)
    frames = [GROUND + p.defs + p.frames[0]] + p.frames[1:]
    b.swf(d / 'test.swf', v, vm, w, h, frames, low, script1(p.set), lambda g: script2(g, p.set))
    data = (d / 'test.swf').read_bytes()
    assert data.count(ground) == 1
    (d / 'test.swf').write_bytes(data.replace(ground, GROUND))
    b.toml(d, 'low' if low else 'high', 'drawn\n', len(frames) + 1)


def main():
    for v in (6, 7):   # line and clip rules of older movies
        write(f'clip_a1_v{v}_high', clips(), 1, v, False)
    for vm, v in ((1, 8), (1, 13), (2, 13)):
        t = f'a{vm}_v{v}'
        for low in (True, False):
            q = 'low' if low else 'high'
            write(f'field_{t}_{q}', fields(), vm, v, low)
            write(f'clip_{t}_{q}', clips(), vm, v, low)
            write(f'edges_{t}_{q}', fields(True), vm, v, low)
            if (vm, v) != (1, 13):
                write(f'clipbox_{t}_{q}', clips(True), vm, v, low)
            if (vm, v) != (1, 13):
                for when in ('f1', 'f5', 'move', 'over'):
                    write(f'static_{t}_{when}_{q}', statics(when), vm, v, low)
        if (vm, v) == (1, 13):
            write(f'static_{t}_f1_high', statics('f1'), vm, v, False)
        else:
            write(f'dup_{t}', dup(range(12)), vm, v, False)
            for i, k in enumerate(KINDS):
                write(f'dup_{t}_{k}', dup([i]), vm, v, False)


if __name__ == '__main__':
    main()
