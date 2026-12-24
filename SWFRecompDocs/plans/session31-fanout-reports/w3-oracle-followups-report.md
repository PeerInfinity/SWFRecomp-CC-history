# w3-oracle-followups: rules corrected by Flash Player 32 captures

Grade with **`categories=full`**, in **both modes**: the recompiler's DefineText emission, AVM2 text and `tag.c` / `action.c` (shared by both modes) change. Rebuild the recompiler first.
Base: `origin/master` 61a842cc, merged into the branch. Upstream Ruffle consulted: a2040c9aea45a91f73cfef708bf5f8a9b74446a4.

**New files** (under `ruffle-tests/tests/swfs/`, all in the patch):

- `regression/avm1_embed_mixed_style_v8/`: `output.expected.png`
- `regression/avm1_init_first_proto_read_v6/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm1_init_first_proto_read_v7/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm1_init_first_proto_read_v8/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm1_placed_onconstruct_inherited/`: `create_test_swf.py`, `output.txt`, `test.swf`, `test.toml`
- `regression/avm1_rewind_instance_numbers_button/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm1_rewind_instance_numbers_button_control/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm1_rewind_instance_numbers_sprite/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm1_rewind_instance_numbers_sprite_control/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm1_rewind_instance_numbers_text/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm1_rewind_instance_numbers_text_control/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm1_swf5_string_bytes/`: `bom.xml`, `cp1252.txt`, `cp1252.xml`, `create_test_swf.py`, `output.txt`, `test.swf`, `test.toml`, `utf8.xml`
- `regression/avm1_textsnapshot_runs/`: `create_test_swf.py`, `output.txt`, `test.swf`, `test.toml`
- `regression/avm2_textfield_replace_caret_v10/`: `Test.as`, `output.txt`, `test.swf`, `test.toml`
- `regression/avm2_textfield_replace_caret_v11/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm2_textfield_replace_selection_v10/`: `Test.as`, `output.txt`, `test.swf`, `test.toml`
- `regression/avm2_textfield_replace_selection_v38/`: `output.txt`, `test.swf`, `test.toml`
- `regression/avm2_textline_recreate_reset/`: `Test.as`, `output.txt`, `test.swf`, `test.toml`

`avm1_embed_mixed_style_v8/output.expected.png` is the captured Flash picture; its `test.toml` is edited. One line is added to `ruffle-tests/render_canary_tests.txt`.

**Edited source:** `SWFRecomp/src/swf.cpp`; in `SWFModernRuntime`: `include/libswf/tag.h` (comment), `src/actionmodern/action.c`, `src/actionmodern/object.c`, `src/avm2/avm2_text.c`, `src/libswf/tag.c`, `src/utils.c` (comment).

**On the branch, not in the patch (take them from there):** `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one section at the end), `ruffle-tests/tests/swfs/regression/README.md` (8 rows added, one edited), this report.

## Verdicts

| Item | Verdict | Still open |
|---|---|---|
| 1. TextSnapshot | done, all captured lines match | nothing |
| 2. SWF 5 strings | done for `XML.load`, `fromCharCode`, case changes. **`loadVariables` is held back: it conflicts with a Flash golden** | request 1 |
| 3. AVM2 edits below SWF 11 | done, with a corrected rule: the text goes in at the field's old caret, not at the selection's start | request 2 (caret from SWF 11 on) |
| 4. `defaultTextFormat` paragraph properties | done from SWF 10; SWF 9 keeps the old rule. **What separates the two is not proven** | request 3 |
| 5. `recreateTextLine` | done; only the three mouse flags were wrong | nothing |
| 6. Inherited `onConstruct` | done, any frame | nested and goto placements are assumed |
| 7. Rewind instance numbers | done for text fields and buttons | button shapes other than the captured one are assumed |
| 8. Fixtures | 17 new fixtures, one picture | two capture sections left out, see item 8 |

No existing row changes status or trace bytes. Ten new fixtures fail on clean master and pass with the patch; seven are guards that pass on both.

## Before and after

Same box, `--recompile`, `-O0`. Before = clean `origin/master`; after = this patch. Graphics and no-graphics give the same status and the same trace bytes on every row here.

| Test | Before | After |
|---|---|---|
| `regression/avm1_textsnapshot_runs` | output_mismatch | pass |
| `regression/avm1_swf5_string_bytes` | output_mismatch | pass |
| `regression/avm1_placed_onconstruct_inherited` | output_mismatch | pass |
| `regression/avm1_rewind_instance_numbers_button` | output_mismatch | pass |
| `regression/avm1_rewind_instance_numbers_text` | output_mismatch | pass |
| `regression/avm2_textfield_replace_caret_v10`, `_v11` | output_mismatch | pass |
| `regression/avm2_textfield_replace_selection_v10`, `_v38` | output_mismatch | pass |
| `regression/avm2_textline_recreate_reset` | output_mismatch | pass |
| `regression/avm1_rewind_instance_numbers_sprite`, and the three `_control` | pass | pass |
| `regression/avm1_init_first_proto_read_v6`, `_v7`, `_v8` | pass | pass |
| `from_gnash/misc-ming.all/TextSnapshotTest` | pass | pass |
| `from_gnash/actionscript.all/String-v5`, `XML-v5` | pass | pass |
| `from_gnash/actionscript.all/ASnative-v5` | ruffle_matched | ruffle_matched, same bytes |
| `avm1/swf5_encoding`, `avm1/form_loader_encoding_2` | pass | pass |
| `avm2/edittext_set_text_same_after_edits`, `avm2/edittext_set_html_same` | pass | pass |
| `avm2/textblock_recreateline`, `from_shumway/acid/acid-textfield` | pass | pass |
| `loop/loop_test10`, `ResolveEventsTest`, `action_order/action_execution_order_test5` (misc-ming.all) | pass | pass |
| `action_execution_order_test10`, `soft_reference_test1` (misc-swfc.all) | pass | pass |
| `case-v6`, `case-v7`, `case-v8` (actionscript.all), `avm1/movieclip_onconstruct` | pass | pass |

## Gate

Master moved while this was tested, so the full gate ran on 301c80c6 and only the headline rows were repeated on 61a842cc. Between the two, the source changes are in `avm2_bitmap.c`, `avm2_display.c` and `swf.c`, none of which this patch edits. Each round has both legs, clean master and master plus patch.

**On 301c80c6, graphics:**

- **The whole `regression` suite:** before 385 of 395 (the ten new fixtures fail), after **395 of 395**.
- **Rows that use the touched calls**, found by scanning the SWFs: 312 outside `regression/`. That is every row holding one of the call names, every SWF 5-or-lower row, and every row outside `avm2/` whose golden prints an `instanceN` name.
  308 were run here: 288 pass, 18 `ruffle_matched`, and 2 fail on both legs (`avm1/set_property_values/swf4`, `from_shumway/esc`). Status and trace bytes are the same on both legs for all of them. The other four, `avm1/selection` and `Selection-v6`, `-v7`, `-v8`, were run only on the older base d9e2d585: pass, no change.
- **Render canary:** the whole of `render_canary_tests.txt` as it was there, with all of `regression` and the `avm2` and `from_shumway` gate rows: 642 tests, 334 pictures, **all 334 md5-identical**. The only trace or status changes are the ten fixtures.

**On 61a842cc, the tree this patch applies to, both modes:** 40 rows, the table above plus the other `onConstruct` rows and `avm1_rewind_ratio_instance_number`. The same ten change, nothing else.

**Not run:** `from_avmplus` and `stage3d` (not on this box), and **any browser build**. The rewind and `onConstruct` code of items 6 and 7 is compiled there too; `tag.c` compiles without errors or implicit declarations under the browser's defines, but nothing was executed.
A few early runs used four processes at once instead of the brief's two; every result above comes from runs with two.

## Expected-flip ledger

**Trace, new rows, both modes, all `pass`:** the 17 new fixtures listed at the top.
**Trace, existing rows:** no status change expected, and no changed trace.
**Pixels, new comparison:** `regression/avm1_embed_mixed_style_v8` `output` = `pass`. The picture on clean master is the same, so this is a guard, not a gain. Its tolerance is 32: our glyph edges differ from Flash by up to two antialiasing steps (165 channels above 1, largest 32), and a wrongly drawn run differs by 255. At tolerance 1 it fails.
**Pixels, existing rows:** none expected; all 334 pictures compared are identical.

## 1. TextSnapshot

Owners: `action.c` `textSnapshotCapture` :1709, `builtin_ts_hitTestTextNearPos` :2006; `swf.cpp` DefineText :3665.

- `color` is 0xAARRGGBB. A text with no colour record at all reads 0, not opaque black (`TextSnapshotTest.c:212`), so the recompiler starts with alpha 0.
- `indexInRun` is counted from the start of the character's own static text.
- The corners stay unrounded until the text's matrix is applied, then round to a twip.
- A point left of the text gave 0 because its distance equals `closeDist`. The limit is now exclusive. That reading fits every captured call and is the simplest one, but no capture isolates it.

## 2. SWF 5 strings

Owners: `action.c` `swf5CaseUnit` :79237, the `XML.load` and `fromCharCode` arms, `traceTextToUtf8` :41812; `utils.c` `swf5_loaded_text_to_utf8` :1881.

- **`XML.load`** keeps the file's bytes. The second conversion is gone.
- **`fromCharCode`** above 255 gives the high byte, then the low byte unless it is 0.
- **Case changes** go byte by byte over Latin-1 (E0..FE to C0..DE, not F7/D7). Not captured, and left alone: the cp1252 letters in 80..9F, and FF.
- **What separates the capture from the `ASnative` goldens:** `ASnative.as:217` and `:220` call the String native on an object that is not a String, and there bytes above 7F stay (FP32 goldens on Linux and Windows). A String receiver follows the capture.
- **Trace:** Flash writes raw bytes. Our expected files are UTF-8, so a lone byte keeps our spelling. The code comment says so.

**Conflict: `loadVariables`.** The capture keeps the bytes (`ö€` has length 5). The Flash golden of `avm1/form_loader_encoding_2` shows the same bytes spelled as windows-1252, in a file where one line is not valid UTF-8.
All goldens fit one explanation: Flash logs raw bytes, and that golden's log was converted as a whole when it was recorded. We spell each string by itself, so both cannot pass. I kept the double conversion for `loadVariables`; its string value is therefore wrong (length 11, not 5).
*Completion:* request 1. If the raw log shows the plain bytes, add a `flash_fixes` entry for that golden and call `legacy_charset_to_utf8` at `action.c:43299`, as `XML.load` does.

## 3. AVM2 edits below SWF 11

Owners: `avm2_text.c` `txt_replace_selected_text` :5204, `et_edits_at_caret` :5159, `et_selection_after_edit` :1239, `spans_script_replace_text` :1168.

**`VERDICTS.md` misreads one line.** It says the text is inserted at the selection's start. In `sel_caret` at SWF 10, `setSelection(1, 3)` then `replaceSelectedText("X")` gives `Xabcd`, not `aXbcd`; the next one, on `abcd` again with `setSelection(2, 2)`, gives `aYbcd`: the caret was 1 after the first.
So the text goes in at the caret the field had *before* the new selection, and nothing is removed. The field keeps that caret now. This also explains `edittext_set_text_same_after_edits`, and the "off the stage, start 0" guess is gone.

- `replaceText` and `appendText` leave a selection that script has set, clamped to the new length. A selection never set becomes a caret after the text.
- Text that replaces the end of the text takes the field's default format (SWF 38 capture), not the last replaced character's.
- **Caret after `replaceSelectedText` from SWF 11 on, not decided:** at SWF 11 on an input field it moves behind the new text, at SWF 38 on a dynamic field the selection stays. The code moves it for input fields up to SWF 14, the last version `VERDICTS.md` says was run (only the traces for 10 and 11 are archived, so 12 to 14 were not checked). Version and field type are not told apart.

## 4. `defaultTextFormat`

Owner: `avm2_text.c` `spans_default_from_text` :1136. The captures (SWF 10 and 38) carry all paragraph properties over after `setTextFormat` and `appendText("")`. With that rule alone `avm2/edittext_set_html_same` loses its pass: `CENTER` where Flash prints `LEFT`.

Two things set that row apart: it is SWF 9, and its alignment comes from `<p align>` in `htmlText`. Nothing here says which one counts. I used the version, because it needs no record of where a format came from. **If the html is the real reason, SWF 10+ fields filled by html are wrong now and SWF 9 fields filled by `setTextFormat` stay wrong.** Request 3 settles it.

## 5. `recreateTextLine`

Owner: `avm2_text.c` `tl_reset_display_state` :8510. Every property on the `recreate` line was compared. `mouseEnabled`, `mouseChildren` and `doubleClickEnabled` were not reset; the other five already were.

## 6. Inherited `onConstruct`

Owners: `tag.c` `queue_placed_onconstruct` :13501, `aq_dispatch_onconstruct` :13472; `action.c` `actionDispatchPlacedOnConstruct` :46399; flag set in `object.c` `setProperty`.

- **Cost without a handler:** a placement tests one flag (two in a frame with init actions) and returns, by reading the code; it was not timed. The flag is set when a property named `onConstruct` is first created, which costs one length compare per created property. Payloads are recycled and copy no name.
  One exception: a frame that holds a not-yet-run init action still queues, because that action may define the handler; the first such payloads are allocated once.
- All SWFs that contain `onConstruct` were run, 11 rows including the gnash ones and the two `regression/onconstruct_*` rows: no change.
- **Assumed:** nested placements and placements made by a goto run the handler too. The capture has root placements in frames 1 and 2 only.
- `SWF_PLACED_ONCONSTRUCT=0` still turns the whole step off.

## 7. Instance numbers in a rewind

Owners: `tag.c` `ng_rewind_take_instance_number` :13439, `ng_take_button_child_numbers` :13427.

Captured: clip +1, text field +1, a button with one unnamed clip in every state +2. **Assumed for buttons:** the children of the state being shown count (the captured clip is in all states); nested buttons count with their own children; a child clip's own children do not count; a *named* button takes none, not even for its children.
Since f4720425 the browser build runs the same rule. Whether a button's children are already on its display list there when the tag replays was not checked. *Completion:* run the three `avm1_rewind_instance_numbers_*` fixtures in a real browser.

## 8. Fixtures

- The AVM1 fixtures are the captured SWFs, byte for byte, except `avm1_placed_onconstruct_inherited`: its two-frame loop runs at twice the rate in our no-graphics build (see the lead), so the generator adds a third frame with `stop()`, and the golden is the capture up to the first loop.
- `avm1_swf5_string_bytes` leaves out the two `loadVariables` lines of the conflict above.
- **The AVM2 fixtures are not the captured files.** They were compiled again from the archived source with Ruffle's `asc.jar`; `Test.as` is beside them, and all but `replace_caret` are cut to one or two sections. Each golden is the matching lines of the capture.
- Left out: the `scroll` and `advances` sections. They need the embedded `TestFont`, which this box could not compile in. *Completion:* copy the captured SWF.

## New unclaimed leads

- **No-graphics runs a two-frame looping movie at double rate** (2N-1 frame scripts in N ticks). Clean master does the same; graphics is correct. The wrap out of frame 2 goes through `ng_runPendingRootGoto` in the same tick. A `no-graphics` golden of a longer loop could be wrong for that reason.

## LOCAL ORACLE REQUESTS

1. **`avm1/form_loader_encoding_2`, raw log.** Run its `test.swf` in FP32 and keep the log bytes. *Decides:* whether its golden was converted after recording. If the log holds the plain UTF-8 bytes, the golden needs a `flash_fixes` entry and `loadVariables` can follow the capture.
2. **`sel_caret` with both field types.** Run it with `type = "input"` and with `type = "dynamic"`, header versions 11, 14, 15 and 38, printing the selection after `replaceSelectedText` and after `replaceText` with a selection set. *Decides:* whether version or type moves the caret.
3. **`defaultTextFormat.align` after an edit**, header versions 9 and 10: (a) `htmlText = "<p align='center'>x</p>"`, (b) `text = "x"` with `setTextFormat(center)`; after each, `appendText("")`, print `defaultTextFormat.align`, set `htmlText = "y"`, print `htmlText`. *Decides:* the separator in item 4.
4. **Buttons in a rewind** (lower priority): the `button` generator with (a) the child in the over state only, (b) two unnamed children, (c) a named button with an unnamed child. *Decides:* the assumptions in item 7.
