**Embedded-font name matching: DefineFontInfo / DefineFont2 priority and bold/italic selection (S–M; IMPLEMENTATION in wave 1).**

You deliver a LANDABLE patch: follow the **Wave-2 additional rules** in `BRIEFS_COMMON.md` too; deliver `w1-fonts-embed.patch`.

Rows: `fonts/embed_name_font_info_brute_force` (240 of 801 lines) and `fonts/embed_name_font_info_priority` (4 of 10), new upstream, both
measuring which embedded font a TextFormat / html run with (name, bold, italic) selects, seen as text width (40 = found, 0 = not found).
1. Read the upstream commits that added them and Ruffle's current font lookup (`core/src/font.rs`, `library.rs`), then decode the brute-force golden as a
   truth table over (tag kind, FontInfo flags, requested style). Derive one rule and check it on all 801 lines before writing code.
2. Implement in our lookup (grep the AVM1/AVM2 embedded font name resolution; the recompiler parses DefineFontInfo in `SWFRecomp/src/`, so a tag may be dropped
   there). AVM2 `Font.enumerateFonts`/`embedFonts` and FlashPunk text name resolution use the same registry.
3. Gate: every `fonts/`, `text/` and `visual/edittext/` row, every avm1/avm2/gnash row whose SWF has DefineFontInfo/2 or DefineFont2/3 and an EditText with an
   embedded font (scan by tag, name the set), and the text members of the render canary.
Riders if time remains, S only: `atomCount` counts code points (s30 lead N1); one shared SWF-version gate for the DF2 whole-pixel advance (render) and `textWidth` (metric),
from `w2b-lowq-text-report.md` leads.
