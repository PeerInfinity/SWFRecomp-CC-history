#!/usr/bin/env python3
"""Third round of w1-font-ramp. make_probes3.py <repo root> <output dir>   (beside make_probes.py and make_probes2.py)
Static text as in make_probes2.py, with at most about 1,400 glyph images a movie: Flash drew only a part of round 2's find_* sheets (5,600 images).
  names_1, names_2 (black on white): one cell a name and hint (thin, thick): "o" at 8 and at 16 px, plain style; 30 x 16 px, 33 cells a row
  new_dark, new_light: sizes 8 .. 48 for the names round 2 found, in each style
  small_dark, small_light: "osos" at 3, 4, 5, 6, 7 px for every name with a table, plain and italic, and for the default hints"""
import sys
from pathlib import Path
exec(compile((Path(__file__).resolve().parent / 'make_probes2.py').read_text().split("\nif __name__ == '__main__':")[0], str(Path(__file__).resolve().parent / 'make_probes2.py'), 'exec'))

FOUND = ['Bernard MT Condensed', 'Calisto MT', 'Castellar', 'Centaur', 'Felix Titling', 'Imprint MT Shadow', 'OCR A Extended', 'Old English Text MT', 'Onyx', 'Palace Script MT', 'Script MT Bold']
HITS = ['Times New Roman', 'Garamond', 'Georgia', 'Arial', 'Century Gothic', 'Comic Sans MS', 'Verdana', 'Trebuchet MS', 'Helvetica', 'Courier New', 'Impact', 'Arial Black', 'Webdings', 'Tahoma',
        'Lucida Console', 'Century Schoolbook', 'Gill Sans MT', 'Rockwell', 'Bell MT', 'Curlz MT', 'Bodoni MT', 'Engravers MT', 'Footlight MT Light', 'Perpetua']
MONO = '''Albertus MT|Albertus MT Light|Amasis MT|Amasis MT Light|Arial Rounded MT|Arial Rounded MT Bold|Arial Unicode MS|Ashley Script MT|Baskerville MT|Bell MT Std|Bembo|Bembo MT|Binner Gothic|Bodoni MT Ultra Bold|Bodoni MT Light|
Braggadocio|Californian FB|Calvert MT|Cantoria MT|Castellar MT|Centaur MT|Century Gothic Std|Century Schoolbook MT|Century Schoolbook Std|Clarendon MT|Clearface Gothic MT|Colonna|Coronet MT|Corsiva|Dante MT|Desdemona|Dorchester Script MT|
Ehrhardt MT|Ellington MT|Engravers|Eurostile|Felix Titling MT|Figaro MT|Footlight MT|Forte MT|Fournier MT|French Script|Garamond MT|Gill Sans|Gill Sans MT Light|Gill Sans MT Ext Condensed|Gloucester MT|Gloucester Old Style|Goudy Modern MT|
Goudy Old Style|Goudy Old Style MT|Goudy Text MT|Grotesque MT|Haettenschweiler|Imprint MT|Inflex MT|Italian Old Style MT|Joanna MT|Kino MT|Klang MT|Letter Gothic MT|Lydian MT|Matura MT|Mercurius Script MT|Modern MT|Monotype Corsiva|
Neographik MT|New Berolina MT|News Gothic|Nimrod MT|OCR A|OCR-A|OCR B MT|Old English|Old English MT|Onyx MT|Palace Script|Pepita MT|Perpetua Light|Photina MT|Placard MT|Plantin MT|Poliphilus MT|Rockwell MT|Rockwell Light|Runic MT Condensed|
Sabon MT|Script MT|Sassoon Primary|Spectrum MT|Swing Bold|Times New Roman MT Condensed|Times New Roman PS|Times New Roman PSMT|TimesNewRomanPSMT|TimesNewRomanPS|ArialMT|Twentieth Century MT|Van Dijck MT|Walbaum MT|Zeitgeist MT|
Bookshelf Symbol 1|Bookshelf Symbol 2|Bookshelf Symbol 3|Bookshelf Symbol 4|Bookshelf Symbol 5|Monotype.com|Andale Mono|Andale Mono IPA|Marlett|Wingdings|Symbol|Cambria Math|Candara|Constantia|Corbel|Calibri Light|
Segoe|Segoe UI Black|Segoe UI Semilight|Segoe UI Emoji|Sitka Text|Bahnschrift|Ink Free|Javanese Text|Myanmar Text|Gadugi|Lucida Sans|Lucida Bright|Lucida Handwriting|Lucida Sans Typewriter|Lucida Sans Unicode|Lucida Grande|Lucida|
Microsoft Sans Serif|MS Sans Serif|MS Serif|MS Gothic|MS PGothic|MS UI Gothic|MS Mincho|MS PMincho|SimSun|SimHei|MingLiU|PMingLiU|Gulim|Batang|Dotum|Franklin Gothic Medium|Palatino Linotype|Palatino|Book Antiqua|Bookman Old Style|
Century|Berlin Sans FB|Berlin Sans FB Demi|Britannic Bold|Broadway|Brush Script MT|Cooper Black|Elephant|Eras Medium ITC|Jokerman|Papyrus|Tw Cen MT|Harrington|Gill Sans MT Std|Bodoni|Bodoni Std|Perpetua Std|Perpetua MT|Rockwell Std'''.replace('\n', '').split('|')


def names(name, nms):
    s, i = Sheet(name), 0
    for nm in nms:
        for base in ('thin', 'thick'):
            f = s.font(nm, base)
            x, y = 6 + i % 33 * 30, 16 + i // 33 * 16
            s.text([run(f, base, 'o', 8)], 8, x, y)
            s.text([run(f, base, 'o', 16)], 16, x + 10, y)
            s.rows.append((i, x, y, nm, 0, base))
            i += 1
    assert y < 996, y
    s.save()


def small(name, cells, col, paper):
    s = Sheet(name, paper)
    for i, (nm, base, style, hint) in enumerate(cells):
        x, y = 6 + i % 6 * 165, 14 + 14 * (i // 6)
        f = s.font(nm, base, style, hint)
        s.rows.append((i, x, y, nm, style, base, hint))
        for z in (3, 4, 5, 6, 7):
            s.text([run(f, base, 'osos', z, col)], z, x, y)
            x += int(z * 2.6) + 6
    s.save()


if __name__ == '__main__':
    every = list(dict.fromkeys(['Zzyzx', 'Arial', 'Times New Roman'] + NAMES + MONO + ['Zzyzy']))
    print(len(every), 'names')
    h = (len(every) + 1) // 2
    names('names_1', every[:h])
    names('names_2', every[h:])
    hints = [('Zzyzx', b, 0, t) for b, t in (('thin', None), ('thin', -1), ('medium', None), ('thick', None))]
    new = [(n, 'medium', st, None) for n in FOUND for st in range(4)] + hints
    sizes('new_dark', new, 0, 0xFFFFFF)
    sizes('new_light', new, 0xFFFFFF, 0)
    low = [(n, 'medium', st, None) for n in HITS + FOUND for st in (0, 2)] + hints
    small('small_dark', low, 0, 0xFFFFFF)
    small('small_light', low, 0xFFFFFF, 0)
