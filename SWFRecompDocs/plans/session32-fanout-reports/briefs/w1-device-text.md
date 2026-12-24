**Device-font metrics: one family, about ten rows, never attacked as a whole (DIAGNOSIS with a prototype).**

Trace rows: `avm2/edittext_device_transform_layout` (20 lines), `visual/edittext/edittext_device_transform_metrics` (8), `visual/edittext/edittext_device_transform_negative` (41), `fonts/device_font_no_ink` (14), `from_shumway/flash_text_TextField` (4), `from_shumway/flash_text_TextField2` (9), gnash `actionscript.all/TextFormat-v7` (38) and
`-v8` (36, Windows golden), `misc-mtasc.all/TextFieldTest` (1: a height of 17.05 against 18). Images of the same family: `text/auto_size/{width,height,return}` (387 to 900 channels), `visual/fonts/device-font`, `visual/fonts/duplicate_font` (39), `visual/text/String_path_variable_button` (66), `avm2/loader_events`.

Known: FP32 gives `getCharBoundaries` heights of 8 and 16 at sizes 10 and 20 where we give 10 and 20 (`device_font_no_ink`), so ascent and descent are not what we use. Several rows name their font in `test.toml` (`[fonts.*]`), and Flash on Linux reproduced those goldens with that font installed: there the font file is known and
the numbers must follow from its tables.

1. For each row: which font did the recording use, is the file in the corpus, and is the golden Linux or Windows FP32 (`session28-fanout-reports/trace-provenance.md`)? Only rows with a known font file can be derived; list the others and leave them.
2. From the font's tables (`hhea`, `OS/2` typo and win values, `head.unitsPerEm`, advances, hinted or not), find the rule for ascent, descent, leading, line height and advances at each size and under a scaled or mirrored field, and its rounding (whole px? twips?). State it, then check it on every line of the rows you did not fit.
3. Prototype it. Metrics touch every device-text row: price every move by name, against FP32 where a capture exists.
4. Missing answers: a small probe SWF per question under LOCAL ORACLE REQUESTS (we can run FP32 on Linux with any font file installed as a device font).

Do not touch embedded fonts. A sibling owns the gnash `TextField-v6..v8` rows, whose two width lines may be the same rule: say so if you find it.
