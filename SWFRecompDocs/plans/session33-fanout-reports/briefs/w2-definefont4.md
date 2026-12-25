**DefineFont4 text: ligatures, kerning, hinted stems (IMPLEMENTATION).**

`visual/definefont4` has a Flash golden (Linux and Windows alike) and went from 15,975 to 3,474 channels in `w1-text-rows` (read sections 4 to 6 of its report). 1,158 px are left, with known causes:
1. the font's "fi" ligature (GSUB `liga`), after which the second line sits 1 px to the left;
2. kerning (GPOS pair adjustment, class based too);
3. CFF stem hinting of the lower-case letters. The capital "T" is exact.
The recompiler drops GSUB, GPOS and the CFF hints. Bring over what TLF uses by default for Latin text: standard ligatures and kerning. Shape at compile time where the text is known, or keep small tables for the runtime. No new library.
For the stems: find out first, on the golden, whether the letters show Adobe CFF hinting (blue zones, stem snap) or FreeType's light mode, by measuring stem edges of several letters. If exact stems need a full hinter, stop there, land 1 and 2, and price 3.
Also fix `NO_GO_REGISTER.md`'s idea of this row in your report (the coordinator edits the file).
Rows to keep: every TextLine / FTE row (`avm2/textline*`, `text/*`, `regression/*textline*`), and every `definefont4` user. `categories=full`.
Second item if you have room: `BitmapData.draw` of a `TextLine` draws nothing (`avm2_bitmap.c` knows only TextField and StaticText).
Sibling: `w1-high-text` (glyphs at HIGH in `render_webgpu.c`): stay out of the coverage code.
