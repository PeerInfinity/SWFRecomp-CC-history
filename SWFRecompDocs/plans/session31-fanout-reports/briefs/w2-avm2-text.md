**AVM2 text: script edits, tab stops, FTE line lifecycle (IMPLEMENTATION, M each; `avm2_text.c` only).**

1. **TextField edits.** Wave 1 landed a rule for `appendText` / `replaceText` / `replaceSelectedText` that excludes text with line breaks (`w1-avm2-lifecycle-report.md`, rule B5, `spans_script_replace_text`). FP32 has
   since answered it for eighteen cases: `w1-local-oracles/w2-prep/avm2_misc/lnx.txt`, section `off` / `on`, source in `Test.as`, summary in `VERDICTS.md`. Fit ONE rule to all of them (inserted format, `defaultTextFormat`
   afterwards, the selection indices, and whether a selection is replaced) and remove the exclusion. Keep `avm2/edittext_set_text_same_after_edits`, `avm2/edittext_set_html_same` and the `acid-textfield` trace and pixels at least as good.
   The capture's section becomes a `regression/` test.
2. `avm2/edittext_tab_stops` (6 lines: 358.25 against our 286.65, 393.05 against 388.3).
3. `avm2/textblock_line_changes` (44 lines) and `avm2/textblock_recreateline` (34 or more): TextLine lifecycle on recreate. `recreateTextLine` resets the DisplayObject state (blendMode, alpha, parent, filters and the rest),
   and content changes invalidate lines. Sessions 28 and 30 split the mechanism: `session30-fanout-reports/w1-rm-avm2-report.md` bucket K.
4. `from_shumway/acid/acid-text-x`, `from_shumway/acid/acid-textfield`, `from_shumway/flash_text_TextField` and `_TextField2`: re-measure, take a line only when it is not a device-font metric.
Out of scope: device-font metrics and `edittext_device_transform_*`. Gate: every AVM2 TextField, FTE and `visual/edittext` row, traces and images (images md5-identical outside your ledger).
