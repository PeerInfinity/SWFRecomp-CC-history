# w2-avm2-text: AVM2 text edits, tab stops, TextLine lifecycle

**New files:**
- `ruffle-tests/tests/swfs/regression/avm2_textfield_script_edits/`: `test.swf`, `test.toml`, `output.txt`,
  `Test.as`, `create_test_swf.py`
- `SWFRecompDocs/plans/session31-fanout-reports/w2-avm2-text-report.md`, `w2-avm2-text.patch`,
  `w2-avm2-text-probe.as` (oracle source, not built yet)

**Edited:** `SWFModernRuntime/src/avm2/avm2_text.c` (the only source file). Outside the patch, on the branch only:
`ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`, `ruffle-tests/tests/swfs/avm2/ignored_tests.txt` (one entry
pruned), `ruffle-tests/tests/swfs/regression/README.md` (one row). Take these three from the branch.

Grade with `categories=full` (AVM2 change). No no-graphics-only code is touched. The branch is merged with
`origin/master` 716d0d20. Upstream Ruffle consulted: 05ed8059a274860c4016a09e43f0d72356992107.

## Verdicts

| Item | Verdict | Trace flips |
|---|---|---|
| 1. TextField edits | GO, one rule, line-break exclusion removed | +1 `from_shumway/acid/acid-textfield`, and the new fixture |
| 2. Tab stops | GO | +1 `avm2/edittext_tab_stops` |
| 3. TextLine lifecycle | GO | +2 `avm2/textblock_line_changes`, `avm2/textblock_recreateline` |
| 4. `flash_text_TextField` | one of 5 wrong lines fixed, no flip; the other 4 are device-font metrics | 0 |
| 4. `acid-text-x` | HOLD, needs a capture (request 3) | 0 |
| 4. `flash_text_TextField2` | NO-GO, device-font advances | 0 |

Four `ruffle_matched` rows become `pass`. No pixel row changes status.

## Before and after

Graphics mode, same box. Before = clean master dcdf7534c, after = this patch on it. Number = expected lines we miss.

| Test | Before | After |
|---|---|---|
| `avm2/edittext_tab_stops` | ruffle_matched, 6 | pass, 0 |
| `avm2/textblock_line_changes` | ruffle_matched, 42 | pass, 0 |
| `avm2/textblock_recreateline` | ruffle_matched, 34 | pass, 0 |
| `from_shumway/acid/acid-textfield` | ruffle_matched, 5 | pass, 0; picture md5-identical |
| `regression/avm2_textfield_script_edits` | output_mismatch, 17 of 21 | pass, 0 |
| `avm2/edittext_set_text_same_after_edits` | pass | pass |
| `avm2/edittext_set_html_same` | pass | pass |
| `from_shumway/flash_text_TextField` | ruffle_matched, 5 extra lines | ruffle_matched, 4 extra lines |
| `from_shumway/acid/acid-text-x` | ruffle_matched, 1 | unchanged |
| `from_shumway/flash_text_TextField2` | ruffle_matched, 9 | unchanged |

## Gate

477 tests, both legs: every AVM2 row that uses TextField or FTE (429, found by scanning the SWFs), plus the AVM2 members
of `render_canary_tests.txt`. The `visual/edittext` rows not in it are AVM1 and do not run this file.

- Status: 459 pass / 18 ruffle_matched before, 463 / 14 after. The four differences are the flips above; no row got worse.
- Bytes: 583 files (402 traces, 181 PNGs). Six differ: the traces of the four flips, the trace of
  `flash_text_TextField`, and the picture of `avm2/stage3d_fractal` (below). The other 180 PNGs are md5-identical.
- Regression suite: the 12 rows inside the gate, plus `avm2_edittext_placed_cxform`, `avm2_parent_child_static_text`,
  `avm1_edittext_tabstops_metric` and `avm1_edittext_tab_render`: all pass, traces and pictures identical.
- After merging master 716d0d20, only 16 rows were re-run (all headline rows, their neighbours, the fixture):
  same status, traces and pictures as before the merge. The full gate was **not** repeated on the merged tree, nor was
  the AVM1 part of the canary list run.

## Expected-flip ledger

Trace, to `pass`: `avm2/edittext_tab_stops`, `avm2/textblock_line_changes`, `avm2/textblock_recreateline`,
`from_shumway/acid/acid-textfield`; new row `regression/avm2_textfield_script_edits` = `pass`.

Trace, changed text without a flip: `from_shumway/flash_text_TextField` (one FAIL line fewer, stays `ruffle_matched`).

Pixels: no flips. `avm2/stage3d_fractal` changes bytes and keeps failing (upstream `known_failure`): its overlay is
device text with tabs, and the new tab pitch moves it 1 to 2 px (1,923 px differ). It is deterministic, 3 runs per leg.
On this box the fractal itself is not drawn, so the distance to the golden says nothing about the tab change.

## 1. TextField edits

Owner: `spans_script_replace_text` `avm2_text.c:1155`; callers `txt_replace_selected_text` :5154, `txt_append_text` :5294,
`txt_replace_text` :5311.

- **Format of new text.** Text that replaces a range takes the format of the character *after* the range. Text that is
  only inserted takes the format of the character *before* it; at the start, or right after a line break, the default.
- **`defaultTextFormat`** then becomes the first character's format, or for `replaceSelectedText` the format the new
  text took. An empty string changes it too. Alignment is not taken over (`edittext_set_html_same`).
- **Selection:** a caret after the new text; `replaceSelectedText` leaves it as it was.
- **A selection is replaced**, on and off the stage.

The rule fits all 18 capture cases, both goldens, and the trace and picture of `acid-textfield`. The capture and the
traces alone also allow "the character before the end of the range" for replacements. Only the picture rules that out:
`replaceText(5, 7, "ef")` over two grey letters comes out blue, like the letter behind them. An intermediate version
with that reading passed every trace and made the picture worse.

**One golden contradicts the capture.** `edittext_set_text_same_after_edits` (SWF 10, off the stage, selection 0..1)
removes nothing; the capture (SWF 38, off the stage, 1..3) replaces. The exception is limited to what was seen: off the
stage, start 0, SWF 10 or below. This is a guess about which condition matters (request 1).

Fixture: the captured SWF runs unrelated sections owned by other slots, so `create_test_swf.py` cuts every section but
`tf` out of its bytecode. `output.txt` is that section of the FP32 trace with one change: the Linux default face
`Times` is written `Times New Roman`, as in every Windows golden.

## 2. Tab stops

Owner: `lc_tab` :3591, `lc_wrap_mode` :3722, `wrap_line` :3736.

Default stops are multiples of `4 * floor((ascent + descent) / 2)` twips at the run's size, from the field's left edge.
The golden needs exactly 832 twips (ascent + descent = 417). The AVM1 rows `edittext_tab_stops` (326 gives 652) and
`avm1_edittext_tabstops_metric` (214 gives 428, 429 gives 856) agree. The other wrong value, 393.05, is a word after a
tab: with no other place to break the line, Flash cuts that word by character (390 + one 3.05 px "i").

## 3. TextLine lifecycle

Owner: `tl_link` :8330, `tl_release` :8288, `tl_reset_display_state` :8446, `tb_recreate_text_line` :8490, `tb_set_content` :8068.

- A new line after `previousLine` drops the old lines that end inside its range. Old lines are laid end to end by
  *length* from `previousLine`. The dropped run reads `"invalid"`, keeps its `textBlock` and its inner links; the rest
  stays linked behind the new line.
- `recreateTextLine` releases the line, resets it as a display object, and links it again. `previousLine === textLine`
  throws #2004 (from Ruffle's `TextBlock.as`).
- Setting `content` invalidates the lines in the chain.

## 4. The Shumway rows

- `flash_text_TextField`: `bottomScrollV` read 1 at `scrollV` 2, in a field lower than one line. It is now never below
  `scrollV` (`txt_get_bottom_scroll_v` :9157). With Flash's shorter Arial line the row could also pass without this clamp, so
  the clamp itself is not proven (request 5). The other four lines are Arial's height, ascent, descent and leading.
- `acid-text-x`: 168 expected, 167.95 ours. "xXx" in embedded Verdana Bold 100 is 210.16 px wide; 168 needs exactly 210,
  which is each advance rounded to a whole pixel (67 + 76 + 67). The field uses advanced anti-aliasing with pixel
  grid fit, so that may be the cause; rounding `x` alone fits too. One value cannot decide, and the first reading would
  move the glyphs of every such field. **Completion:** request 3, then round advances in `avm2_text.c`'s layout.
- `flash_text_TextField2`: line breaks at width 30 in device Times 20 (we fit two letters per line, Flash's trace keeps
  each line whole). Not looked into beyond the re-measure. **Completion:** Flash's device Times metrics, out of scope.

## Refutations

- *"recreateTextLine resets parent"* (brief): it does not. The golden prints the same `parent`, `stage` and `name`.
- *"Off the stage replaceSelectedText removes nothing"* (session 31 wave 1): only in the SWF 10 golden.
- *"Text with a line break follows another rule"* (wave 1): one rule covers it.
- *`acid-textfield` is a trace NO-GO*: the trace passes now. The pixel NO-GO in `NO_GO_REGISTER.md` stands.

## Not verified by any capture

- Whether margins, indents, leading, bullets and tab stops stay behind like alignment does (request 2).
- The format when a replaced range ends the text: we use the last replaced character's (request 1, ranges 2..4 and 0..4).
- That `recreateTextLine` resets `filters`, `scrollRect` and colour offsets; that `mouseEnabled` and the like stay (request 4).

## New unclaimed leads

- **AVM1 default tab pitch is 2 twips too wide when ascent + descent is odd.** `tag.c` `tf_default_tab_stop` and
  `ng_shared.c` `ng_set_tab_font` use `2 * (ascent + descent)`; the AVM2 golden needs `4 * floor(sum / 2)`. No AVM1
  golden separates them. Outside this slot's file.
- `Avm2TextLineExt.block_chain` (`include/avm2/avm2_globals.h`) has no reader or writer left and can go.

## LOCAL ORACLE REQUESTS

Build `w2-avm2-text-probe.as` (beside this report) with mxmlc at SWF 10 **and** SWF 38, with `TestFont.ttf` from
`ruffle-tests/tests/swfs/avm2/edittext_bottom_scroll_v_basic/` beside it, and capture FP32's trace. It has never been
compiled. Its sections answer:

1. `sel`: when a selection is replaced (version, stage, start), and the format at the end of the text.
2. `paragraph`: which properties `defaultTextFormat` takes from the text.
3. `advances`: embedded glyph advances and centred `x` per anti-alias and grid-fit mode.
4. `recreate`: what `recreateTextLine` resets.
5. `scroll`: `bottomScrollV` in a field lower than one line.
