#!/usr/bin/env python3
"""Second round of w1-font-ramp. make_probes2.py <repo root> <output dir>   (beside make_probes.py)
All static text in an AVM1 movie of version 10, HIGH, 1000 x 1000. Fonts as in make_probes.py, copy i moved by (i % 50, i / 50) of 20480 units.
  find_1, find_2 (black on white), find_light_1, _2 (white on black): a cell of 30 x 14 px per name, style (0, bold, italic, both) and hint
      (the thin font, the thick font): "os" at 8 px and "o" at 16 px; 33 cells a row. Which names have a table of their own.
  tints: cells of "o" at 12, 16, 28 px in many colours on black, for the exact step from dark to light text; then colour transforms, and two colours in one text
  sizes_light_1, _2 (white on black), sizes_dark: make_probes.py's cells (sizes 8 .. 48) for the names known so far, in each style"""
import struct
import sys
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
exec(compile((Path(__file__).resolve().parent / 'make_probes.py').read_text().split("\nif __name__ == '__main__':")[0], str(Path(__file__).resolve().parent / 'make_probes.py'), 'exec'))

OFFICE = '''Agency FB|Algerian|Andy|Baskerville Old Face|Bernard MT Condensed|Blackadder ITC|Bodoni MT Black|Bodoni MT Condensed|Bodoni MT Poster Compressed|Bradley Hand ITC|
Calisto MT|Castellar|Centaur|Chiller|Colonna MT|Copperplate Gothic Light|Edwardian Script ITC|Eras Bold ITC|Eras Demi ITC|Eras Light ITC|Felix Titling|Forte|Franklin Gothic Book|
Franklin Gothic Demi|Franklin Gothic Demi Cond|Franklin Gothic Heavy|Franklin Gothic Medium Cond|Freestyle Script|French Script MT|Gigi|Gill Sans MT Condensed|Gill Sans MT Ext Condensed Bold|
Gill Sans Ultra Bold|Gill Sans Ultra Bold Condensed|Gloucester MT Extra Condensed|Goudy Stout|Harlow Solid Italic|High Tower Text|Imprint MT Shadow|Informal Roman|Juice ITC|Kristen ITC|
Kunstler Script|Lucida Calligraphy|Lucida Fax|Lucida Blackletter|Lucida Sans Demibold Roman|Magneto|Maiandra GD|Matura MT Script Capitals|Mistral|Modern No. 20|Niagara Engraved|Niagara Solid|
OCR A Extended|Old English Text MT|Onyx|Palace Script MT|Parchment|Perpetua Titling MT|Playbill|Poor Richard|Pristina|Rage Italic|Ravie|Rockwell Condensed|Rockwell Extra Bold|
Script MT Bold|Showcard Gothic|Snap ITC|Stencil|Tempus Sans ITC|Tw Cen MT Condensed|Tw Cen MT Condensed Extra Bold|Viner Hand ITC|Vivaldi|Vladimir Script|Wide Latin|Wingdings 2|Wingdings 3|
MS Reference Sans Serif|MS Reference Specialty|MS Outlook|Bookshelf Symbol 7|MT Extra|Albertus|Albertus Medium|Albertus Extra Bold|Antique Olive|CG Omega|CG Times|Clarendon Condensed|Coronet|
Letter Gothic|Univers Condensed|Abadi MT Condensed Light|Abadi MT Condensed|Abadi MT Condensed Extra Bold|Bookdings|Holidays MT|Monotype Sorts|News Gothic MT|OCRB|Westminster|
Kartika|Vrinda|Sylfaen|Aharoni|David|FrankRuehl|Levenim MT|Miriam|Miriam Fixed|Narkisim|Rod|Andalus|Arabic Transparent|Simplified Arabic|Simplified Arabic Fixed|Traditional Arabic|
Angsana New|AngsanaUPC|Browallia New|BrowalliaUPC|Cordia New|CordiaUPC|DilleniaUPC|EucrosiaUPC|FreesiaUPC|IrisUPC|JasmineUPC|KodchiangUPC|LilyUPC|FangSong|KaiTi|NSimSun|DFKai-SB|MingLiU_HKSCS|
BatangChe|DotumChe|GulimChe|Gungsuh|GungsuhChe|Malgun Gothic|Meiryo|Meiryo UI|Microsoft YaHei|Microsoft JhengHei|Nyala|Euphemia|Plantagenet Cherokee|Leelawadee|Gabriola|Ebrima|
Segoe Print|Segoe Script|Segoe UI Light|Segoe UI Semibold|Segoe UI Symbol|Small Fonts|System|Terminal|Fixedsys|Roman|Script|Modern|MV Boli|Tahoma Bold|Verdana Italic|
American Typewriter|Apple Symbols|AppleGothic|Arial Hebrew|Big Caslon|Brush Script|Geeza Pro|Gill Sans Light|Helvetica CE|Herculanum|Hiragino Kaku Gothic Pro|Hiragino Mincho Pro|Lucida Grande CE|
Menlo|Plantagenet|Savoye LET|Snell Roundhand|Symbol MT|Times CE|Times Roman|Zapf Dingbats|Zapfino|ITC Zapf Dingbats|ITC Garamond|ITC Avant Garde Gothic|ITC Bookman|Avant Garde|Bookman|
New Century Schoolbook|New Century Schlbk|Zapf Chancery|Helvetica Narrow|Helvetica Black|Helvetica Light|Helvetica Condensed|HelveticaNeue|Helvetica LT Std|Helvetica Neue LT Std|Univers LT Std|
Frutiger LT Std|Futura Std|Futura Medium|Futura Bk BT|Garamond 3|AGaramond|Stone Sans|Stone Serif|Syntax|Akzidenz Grotesk|Letter Gothic Std|OCR A Std|OCR B Std|Kozuka Gothic Pro|Kozuka Mincho Pro|
Trade Gothic|News Gothic|News Gothic Std|Bell Gothic Std|Birch Std|Blackoak Std|Chaparral Pro|Cooper Std|Giddyup Std|Hobo Std|Lithos Pro|Mesquite Std|Nueva Std|Poplar Std|Prestige Elite Std|
Rosewood Std|Stencil Std|Tekton Pro|Charlemagne Std|Orator Std|Adobe Jenson Pro|Arno Pro|Bickham Script Pro|Arial Monospaced|Arial Monospaced MT|Arial MT|Courier New CE|Courier Std|Courier 10 Pitch|
Times New Roman CE|Times New Roman MT|Times New Roman MT Std|Times LT Std|Times Ten|Verdana CE|Georgia CE|Georgia Ref|Trebuchet MS CE|Comic Sans MS CE|Tahoma CE|Impact CE|Kabel|Lubalin Graph|
Nimbus Sans L|Nimbus Roman No9 L|Nimbus Mono L|URW Gothic L|Luxi Sans|Luxi Serif|Luxi Mono|Bitstream Vera Serif|Bitstream Vera Sans Mono|DejaVu Serif|DejaVu Sans Mono|FreeSans|FreeSerif|FreeMono|
Standard 07_53|04b_03|PF Ronda Seven|MetaBold-Roman|InputMono Bold|Arial Italic|Arial Bold Italic|Arial Black Regular|Courier New Bold|Comic Sans MS Bold|Trebuchet MS Bold|Century Gothic Bold|
\uff2d\uff33 \u30b4\u30b7\u30c3\u30af|\uff2d\uff33 \uff30\u30b4\u30b7\u30c3\u30af|\uff2d\uff33 \u660e\u671d|\uff2d\uff33 \uff30\u660e\u671d|\u5b8b\u4f53|\u9ed1\u4f53|\u7d30\u660e\u9ad4|\u65b0\u7d30\u660e\u9ad4|\uad74\ub9bc|\ubc14\ud0d5|\ub3cb\uc6c0'''.replace('\n', '').split('|')
NAMES = list(dict.fromkeys(KNOWN + MORE + OFFICE))


def text(cid, runs, size):
    """DefineText: runs = [(font id, glyph indices, advances, colour)]; the pen starts at 0, the base line is y = 0"""
    d = struct.pack('<H', cid) + rect(-100, 2000, -1200, 400) + b'\0' + bytes([2, 12])
    x = 0
    for f, gi, ad, col in runs:
        d += bytes([0x8D]) + struct.pack('<H', f) + col.to_bytes(3, 'big') + struct.pack('<hH', x, size * 20)
        b = a1.Bits()
        for g, a in zip(gi, ad):
            b.u(g, 2).s(a, 12)
        x += sum(ad)
        d += bytes([len(gi)]) + b.bytes()
    return tag(11, d + b'\0') + tag(74, struct.pack('<HBffB', cid, 1 << 6, 0.0, 0.0, 0))


def run(fid, base, s, size, col=0):
    gi = [' os'.index(c) for c in s]
    return fid, gi, [int(BASE[base][2][g] * size / 1024) for g in gi], col


def put(depth, cid, x, y, cx=None):
    """cx = (multiply 4 x 256, add 4)"""
    t = struct.pack('<BHH', 6 | (8 if cx else 0), depth, cid) + a1.matrix_translate(x * 20, y * 20)
    if cx:
        n = 10
        b = a1.Bits().u(1, 1).u(1, 1).u(n, 4)
        for v in cx:
            b.s(v, n)
        t += b.bytes()
    return tag(26, t)


class Sheet:
    def __init__(self, name, paper=0xFFFFFF):
        self.name, self.paper, self.defs, self.head, self.n, self.fonts, self.rows = name, paper, [], [], 0, {}, []

    def font(self, name, base, style=0, hint=None):
        k = name, base, style, hint
        if k not in self.fonts:
            i = len(self.fonts)
            met, gl, adv, zr, codes, own = BASE[base]
            keep = globals()['shape']
            globals()['shape'] = lambda cs, dx, dy: keep(cs, i % 50, i // 50)
            self.defs.append(font3(1 + i, name, base, style, hint, 0))
            globals()['shape'] = keep
            self.fonts[k] = 1 + i
        return self.fonts[k]

    def text(self, runs, size, x, y, cx=None):
        self.n += 1
        self.defs.append(text(10000 + self.n, runs, size))
        self.head.append(put(self.n, 10000 + self.n, x, y, cx))

    def save(self):
        b = b''.join(self.defs + self.head)
        w = wrap(10, 1000, 1000, b + tag(12, set_member(path('_root'), '_quality', 'HIGH') + a1.trace_str('ok') + a1.STOP + b'\0') + a1.show_frame(), 1, 0)
        w = w.replace(tag(9, b'\xff\xff\xff'), tag(9, self.paper.to_bytes(3, 'big')), 1)
        save(self.name, w)
        (OUT / self.name / 'cells.txt').write_text(''.join('\t'.join(str(v) for v in r) + '\n' for r in self.rows))


def find(name, names, col, paper):
    s, i = Sheet(name, paper), 0
    for nm in names:
        for style in range(4):
            for base in ('thin', 'thick'):
                f = s.font(nm, base, style)
                x, y = 5 + i % 33 * 30, 14 + i // 33 * 14
                s.text([run(f, base, 'os', 8, col)], 8, x, y)
                s.text([run(f, base, 'o', 16, col)], 16, x + 14, y)
                s.rows.append((i, x, y, nm, style, base))
                i += 1
    assert y < 996, y
    s.save()


def sizes(name, cells, col, paper):
    s = Sheet(name, paper)
    for i, (nm, base, style, hint) in enumerate(cells):
        x, y = 6 + i % 3 * 332, 34 + 34 * (i // 3)
        f = s.font(nm, base, style, hint)
        for z in SZ:
            t = 'os' if z <= 12 else 'o'
            s.text([run(f, base, t, z, col)], z, x, y)
            x += int(z * (1.25 if z <= 12 else .65)) + 5
        s.rows.append((i, 6 + i % 3 * 332, y, nm, style, base, hint))
    s.save()


def tints():
    s = Sheet('tints', 0)
    f = s.font('Zzyzx', 'medium')
    i = 0

    def cell(col, cx=None, second=None):
        nonlocal i
        x, y = 6 + i % 15 * 66, 26 + i // 15 * 26
        for z in (12, 16, 28):
            s.text([run(f, 'medium', 'o', z, col)] + ([run(f, 'medium', 'o', z, second)] if second is not None else []), z, x, y, cx)
            x += int(z * (.65 if second is None else 1.25)) + 6
        s.rows.append((i, 6 + i % 15 * 66, y, '%06X' % col, cx, second))
        i += 1 if second is None else 2
    for g in range(0xBE, 0xD0):
        cell(g * 0x10101)
    for v in range(0x80, 0x100, 5):
        cell(0xFF0000 | v << 8)          # FF g 00
        cell(0xFF00FF | v << 8)          # FF g FF
    for v in range(0, 0x100, 5):
        cell(0x00FF00 | v << 16)         # r FF 00
        cell(0x00FFFF | v << 16)         # r FF FF
        cell(0xC8C800 | v)               # C8 C8 b
        cell(0xD2BE00 | v)
        cell(0xBED200 | v)
    one = (256,) * 4
    for col, cx in ((0x000000, one + (255, 255, 255, 0)), (0x808080, one + (127, 127, 127, 0)), (0xC0C0C0, one + (40, 40, 40, 0)), (0xFFFFFF, (128, 128, 128, 256, 0, 0, 0, 0)),
                    (0xD0D0D0, (180, 180, 180, 256, 0, 0, 0, 0)), (0xFFFFFF, (256, 256, 256, 128, 0, 0, 0, 0)), (0xFFFFFF, (256, 0, 0, 256, 0, 0, 0, 0))):
        cell(col, cx)
    for a, b in ((0xFFFFFF, 0x808080), (0x808080, 0xFFFFFF)):
        cell(a, None, b)
    s.save()


if __name__ == '__main__':
    print(len(NAMES), 'names')
    h = (len(NAMES) + 1) // 2
    for k, q in enumerate((NAMES[:h], NAMES[h:])):
        find('find_%d' % (k + 1), q, 0, 0xFFFFFF)
        find('find_light_%d' % (k + 1), q, 0xFFFFFF, 0)
    tints()
    hits = ['Times New Roman', 'Garamond', 'Georgia', 'Arial', 'Century Gothic', 'Comic Sans MS', 'Verdana', 'Trebuchet MS', 'Helvetica', 'Courier New', 'Impact', 'Arial Black', 'Webdings', 'Tahoma',
            'Lucida Console', 'Century Schoolbook', 'Gill Sans MT', 'Rockwell', 'Bell MT', 'Curlz MT', 'Bodoni MT', 'Engravers MT', 'Footlight MT Light', 'Perpetua']
    cells = [(n, 'medium', st, None) for n in hits for st in range(4)] + [('Zzyzx', b, 0, h) for b, h in (('thin', None), ('thin', -1), ('medium', None), ('thick', None))]
    sizes('sizes_light_1', cells[:60], 0xFFFFFF, 0)
    sizes('sizes_light_2', cells[60:], 0xFFFFFF, 0)
    sizes('sizes_dark', [c for c in cells if c[0] in ('Bell MT', 'Curlz MT', 'Bodoni MT', 'Engravers MT', 'Footlight MT Light', 'Perpetua', 'Lucida Console', 'Century Schoolbook', 'Gill Sans MT', 'Rockwell')], 0, 0xFFFFFF)
