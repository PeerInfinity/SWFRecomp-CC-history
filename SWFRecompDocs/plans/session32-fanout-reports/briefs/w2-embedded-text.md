**Embedded text: imported fonts, right alignment, wrapping, and broken words (IMPLEMENTATION).**

Evidence is in `w1-device-text-report.md` and `w1-gnash-textfield-report.md`; both patches are on master.

1. gnash `TextFormat-v7` (38 lines) and `-v8` (36): the font is Bitstream Vera Sans, a DefineFont2 IMPORTED from `Dejagnu.swf` as `dejafont`. The name lookup misses in `textFormatGetTextExtent`. The goldens are identical on Linux and Windows. Expected: 2 rows. Fix the line in `SWFRecompDocs/plans/NO_GO_REGISTER.md` that files them under device fonts.
2. `avm2/edittext_device_transform_layout` (8 lines): right-aligned EMBEDDED text stops one twip short. Price every right-aligned embedded row, trace and pixel, before you change the rule.
3. `from_shumway/flash_text_TextField2` (golden = FP32 Windows): an embedded `Times Roman` field with 14 glyphs wraps `FIRST LINE` after two letters. Then `flash_text_TextField`: say what is left and whether it needs Arial.
4. The probes of the caret and wrap rules: `wave-1-captures/tf_v{6,7,8}.lnx.txt` and the picture `wave-1-captures/wave-2-prep/tf_v8.lnx.png` (build with `w1-gnash-textfield/create_probe.py`). Compare with ours line by line. They settle the caret width, the resize on a late type change, `textWidth` and `textHeight` of broken words, and how
   the words are painted. Known differences in ours: the trailing space of a word broken by characters gets a line of its own (`tf_ww_wrap_line` in `tag.c`, `avm2_text.c`), and a field whose only word is broken counts one line too many.
5. `text/auto_size/{width,height,return}` and `visual/fonts/duplicate_font` use embedded fonts, but their goldens are NOT Flash (`session31-fanout-reports/w3-local-oracles/pixel-provenance/README.md`): do not fit to them.

The LOW drawing of AVM2 and static text belongs to `w1-lowq-scenes`: change layout only. `categories=full`.
