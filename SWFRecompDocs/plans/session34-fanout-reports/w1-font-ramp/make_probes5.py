#!/usr/bin/env python3
"""Fifth round of w1-font-ramp. make_probes5.py <repo root> <output dir>   (beside make_probes.py, 2, 3 and 4)
  end_dark, end_light: sizes 3 .. 48 for the three names round 4 found, in each style
  names_4: full names ("Lucida Fax Regular") of Office's and Windows' fonts, as names_3"""
import sys
from pathlib import Path
exec(compile((Path(__file__).resolve().parent / 'make_probes4.py').read_text().split("\nif __name__ == '__main__':")[0], str(Path(__file__).resolve().parent / 'make_probes4.py'), 'exec'))

FAMILIES = '''Lucida Sans|Lucida Bright|Lucida Fax|Lucida Calligraphy|Lucida Handwriting|Lucida Sans Typewriter|Lucida Sans Unicode|Lucida Blackletter|Perpetua Titling MT|Footlight MT|Bernard MT|Bernard MT Condensed|Centaur|Castellar|Curlz MT|Engravers MT|
Felix Titling|Forte|Imprint MT Shadow|Matura MT Script Capitals|OCR A Extended|Old English Text MT|Onyx|Palace Script MT|Script MT|Bodoni MT Black|Bodoni MT Condensed|Bodoni MT Poster Compressed|Goudy Old Style|Goudy Stout|High Tower Text|
Franklin Gothic Book|Franklin Gothic Medium|Franklin Gothic Demi|Franklin Gothic Heavy|Gill Sans MT Condensed|Gill Sans MT Ext Condensed|Gill Sans Ultra Bold|Gloucester MT Extra Condensed|Haettenschweiler|Maiandra GD|Monotype Corsiva|
Rockwell Condensed|Rockwell Extra|Rockwell Extra Bold|Tw Cen MT Condensed|Berlin Sans FB|Berlin Sans FB Demi|Californian FB|Agency FB|Eras ITC|Papyrus|Arial Rounded MT|Arial Unicode MS|Palatino Linotype|Century|Baskerville Old Face|Cooper|Cooper Black|
Elephant|Harlow Solid|Rage|Abadi MT Condensed|Andale Mono|Andale Mono IPA|News Gothic MT|Webdings|Wingdings|Symbol|Marlett|Microsoft Sans Serif|Sylfaen|Candara|Constantia|Corbel|Calibri|Cambria|Consolas|Segoe UI|Colonna MT|Brush Script MT'''.replace('\n', '').split('|')
FULL = [n + s for n in FAMILIES for s in (' Regular', ' Light', ' Bold', ' Italic', ' Demibold')]


def tiny(name, cells, col, paper):
    s = Sheet(name, paper)
    for i, (nm, base, style, hint) in enumerate(cells):
        y = 34 + 34 * i
        f = s.font(nm, base, style, hint)
        s.rows.append((i, 6, y, nm, style, base, hint))
        x = 6
        for z in [3, 4, 5, 6, 7] + SZ:
            t = 'osos' if z < 8 else 'os' if z <= 12 else 'o'
            s.text([run(f, base, t, z, col)], z, x, y)
            x += int(z * (2.6 if z < 8 else 1.25 if z <= 12 else .65)) + 6
    s.save()


if __name__ == '__main__':
    three = [(n, 'medium', st, None) for n in ('Lucida Sans Regular', 'Perpetua Titling MT Light', 'default') for st in range(4)]
    tiny('end_dark', three, 0, 0xFFFFFF)
    tiny('end_light', three, 0xFFFFFF, 0)
    old = set(NAMES + MONO + STYLED + CAT)
    more = [n for n in dict.fromkeys(FULL) if n not in old]
    print(len(more), 'more names')
    names16('names_4', ['Zzyzx', 'Arial', 'Times New Roman'] + more)
