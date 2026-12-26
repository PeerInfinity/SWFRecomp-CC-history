#!/usr/bin/env python3
"""Fourth and last round of w1-font-ramp. make_probes4.py <repo root> <output dir>   (beside make_probes.py, 2 and 3)
  last_dark, last_light: sizes 8 .. 48 for the five names round 3 found, in each style
  names_3: more names (Monotype's catalogue, Microsoft's fonts, styles as names), as names_1; 16 px only, one row of thin and thick a name"""
import sys
from pathlib import Path
exec(compile((Path(__file__).resolve().parent / 'make_probes3.py').read_text().split("\nif __name__ == '__main__':")[0], str(Path(__file__).resolve().parent / 'make_probes3.py'), 'exec'))

FOUND4 = ['Andale Mono IPA', 'Arial Italic', 'Forte', 'Matura MT Script Capitals', 'Tw Cen MT']
STYLED = [n + s for n in ('Times New Roman', 'Georgia', 'Courier New', 'Verdana', 'Trebuchet MS', 'Comic Sans MS', 'Century Gothic', 'Garamond', 'Tahoma', 'Helvetica', 'Rockwell', 'Gill Sans MT', 'Tw Cen MT',
          'Century Schoolbook', 'Bodoni MT', 'Perpetua', 'Calisto MT', 'Bell MT', 'Lucida Console', 'Arial Black', 'Impact', 'Arial Narrow', 'Book Antiqua', 'Bookman Old Style')
          for s in (' Italic', ' Bold', ' Bold Italic', ' Regular')] + ['Arial Oblique', 'Arial Regular', 'Helvetica Oblique', 'Helvetica Bold Oblique']
CAT = '''Andale Mono WT J|Andale Mono WT K|Andale Mono WT S|Andale Mono WT T|Andale Sans|Andale Sans UI|Andale Sans IPA|Andale WT|Andale WT J|Andale WT K|Andale WT S|Andale WT T|Andale Duospace WT|Arial Unicode|Arial MT Black|Arial Black Italic|
Arial CE|Arial CYR|Arial Greek|Arial TUR|Arial Baltic|Arial (Hebrew)|Arial (Arabic)|Arial Narrow Special G1|Arial Special G1|Arial Alternative|Arial Alternative Symbol|Arial Terminal|Times New Roman CYR|Times New Roman Greek|Times New Roman TUR|
Times New Roman Baltic|Times New Roman Special G1|Courier New CYR|Courier New Greek|Courier New TUR|Courier New Baltic|Verdana Ref|MS Sans Serif Ref|Bookman Old Style Condensed|Bodoni MT Black Italic|Bodoni Book|Bodoni Bold Condensed|
Almanac MT|Augsburger Initials|Bauer Bodoni|Beesknees ITC|Berlin Sans|Biondi|Bon Apetit MT|Botanical MT|Braggadocio MT|Bremen Bd BT|Briem Script|Broadway MT|Buffalo Gal|Cezanne|Chaucer|Cheltenham|Chicago|Clarendon|Contemporary Brush|
Directions MT|Eckmann|Electronica|Falstaff|Falstaff MT|Festival|Fine Hand|Flexure|Frutiger|Futura|Futura Md BT|Futura Lt BT|Geneva|Glyphic Series|Goudy Bold|Goudy Handtooled BT|Goudy Catalogue MT|Graphic Light|Haettenschweiler MT|
Harlow|Headline MT|Ironwood Std|Kaufmann|Keystrokes MT|Kidprint|Kidprint MT|Klang|Latin MT|Latin MT Condensed|Letter Gothic L|Lucida Sans Regular|Marigold|Mead Bold|Mercurius|Meridien|Microsoft Logo|Microsoft Yi Baiti|Milano|Ms Reference Serif|
MS Reference Serif|MS Reference 1|MS Reference 2|MS LineDraw|MS Dialog|MS Dialog Light|MS SystemEx|MS Shell Dlg|MS Shell Dlg 2|Map Symbols|Matura|Minion Web|Monaco|Monotype Modern|New York|New Caledonia|News Gothic Condensed|Nadianne|
Neue Helvetica|Neuzeit Grotesk|OCR B|OCR-B|OCR-B-10 BT|OCR-A BT|OCR A MT|Old Style 7|Optima|Oxford|Palace Script MT Semi Bold|Parade|Parties MT|Pegasus|Pepita|Perpetua Titling MT Light|Plantin|Porcelain|Post Antiqua|Punch|Ransom|
Rockwell Bold Condensed|Ronda ITC|Runic Condensed|Runic MT|Runic|Sabon|Sassoon Infant|Script|Shuriken Boy|Signet Roundhand|Signs MT|Sports MT|Sports Two MT|Sports Three MT|Stop|Studz|Swiss 721 BT|Teletype|Tempus|Thunderbird|Transport MT|
Transit521 BT|Tw Cen MT Std|Tw Cen MT Condensed Bold|TwCenMT|Tw Cen MT Light|Twentieth Century|Twentieth Century Poster|Univers|Univers 55|Univers 45 Light|Vacation MT|Vag Rounded|Van Dijck|Walbaum|Webdings 2|Whimsy ICG|Wingdings Regular|
Bitstream Vera Sans|Trebuchet|Comic Sans|Comic Sans MS Regular|Courier|Times|Garamond Premier Pro|Adobe Garamond|Adobe Garamond Pro|EB Garamond|ITC Garamond Std|Century Old Style|Century Expanded|Century 725|Century 751|New Century|
Old English Text|Old English Five|Onyx BT|Script MT|Bell|Bell Centennial|Bell Gothic|Calisto|Calisto MT Std|Perpetua Bold|Felix|Centaur MT Std|Bernard|Bernard MT|Bernard Condensed|Bernard Fashion BT|Bernard MT Condensed Regular|
Engravers MT Regular|Engravers Gothic BT|Footlight|Footlight Light|Imprint|Imprint Shadow|Curlz|Gill Sans Std|Gill Sans Nova|Gill Sans Ultra Bold MT|Rockwell Nova|Rockwell Std|Lucida Console Regular|Lucida Typewriter|Lucida Bright Math Symbol|
@Arial Unicode MS|@MS Gothic|@SimSun|Raavi|Shruti|Latha|Mangal|Gautami|Tunga|Estrangelo Edessa|MV Boli|Mongolian Baiti|Khmer UI|Lao UI|Aparajita|Kokila|Utsaah|Vijaya|Shonar Bangla|Iskoola Pota|Kalinga|DaunPenh|DokChampa|MoolBoran|
DejaVu Sans|Liberation Sans|Liberation Serif|Liberation Mono|Open Sans|Roboto|Ubuntu|Droid Sans|Lato|Montserrat|Consolas Bold|Calibri Bold|Cambria Bold|Inconsolata|ProFont|Silkscreen|Visitor TT1 BRK|Pixelated|_typewriter|Default|default|None'''.replace('\n', '').split('|')


def names16(name, nms):
    s, i = Sheet(name), 0
    for nm in nms:
        for base in ('thin', 'thick'):
            f = s.font(nm, base)
            x, y = 6 + i % 40 * 24, 16 + i // 40 * 20
            s.text([run(f, base, 'o', 16)], 16, x, y)
            s.rows.append((i, x, y, nm, 0, base))
            i += 1
    assert y < 996, y
    s.save()


if __name__ == '__main__':
    five = [(n, 'medium', st, None) for n in FOUND4 for st in range(4)]
    sizes('last_dark', five, 0, 0xFFFFFF)
    sizes('last_light', five, 0xFFFFFF, 0)
    more = [n for n in dict.fromkeys(STYLED + CAT) if n not in NAMES + MONO]
    print(len(more), 'more names')
    names16('names_3', ['Zzyzx', 'Arial', 'Times New Roman'] + more)
