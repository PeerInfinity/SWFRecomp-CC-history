# s32 w2-embedded-text: imported fonts, right alignment, wrapping, and broken words (IMPLEMENTATION)

Base: written on `origin/master` `f774a516`, then merged with `ae76aa8f`; the patch is against `ae76aa8f`. Upstream Ruffle mirrors: `8ac301c93`. **Grade with `categories=full`** (the patch touches the AVM2 runtime). No recompiler change, no `swf_core.c` / `tag_stubs.c` / `NO_GRAPHICS` arm.

**New files** (all real files on the branch; the patch carries the binaries with `--binary`):

- `ruffle-tests/tests/swfs/regression/avm1_textfield_layout_v6/` and `_v7/`: `test.swf`, `test.toml`, `output.txt`
- `ruffle-tests/tests/swfs/regression/avm1_textfield_layout_v8/`: the same three, `output.expected.png`, `create_test_swf.py` (writes all three SWFs), `SerifMetricSubset.ttf` (Liberation Serif, OFL 1.1, cut to ASCII and renamed; the other two fixtures point at it)

Changed outside the patch paths, on the branch only: `SWFRecompDocs/plans/NO_GO_REGISTER.md`, `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (new entry at the end, one sentence corrected in the
s32 w1-gnash-textfield entry), `ruffle-tests/tests/swfs/from_shumway/ignored_tests.txt` (`flash_text_TextField2` leaves it), `ruffle-tests/tests/swfs/regression/README.md`. **The patch does not contain these four; take them from the branch.**

## Verdicts

| item | verdict | flips |
|---|---|---|
| 1. gnash `TextFormat-v7`, `-v8` | **GO, done** | 2 rows rm to pass. Register line fixed |
| 2. right-aligned embedded text | **GO, done** | `avm2/edittext_device_transform_layout` rm to pass. Price: zero losses, zero pixels moved, 8 rows on the path (below) |
| 3. `flash_text_TextField2` | **GO, done** | rm to pass. The brief's premise is refuted: see below |
| 3b. `flash_text_TextField` | **NO-GO without a font file** | Only Arial's metrics are left. With a face of the same metrics declared for the test, the row passes with this patch |
| 4. the FP32 probes | **GO, done** | all 44 lines at SWF 6, 7 and 8 match; they are now `regression/avm1_textfield_layout_v6`, `_v7`, `_v8` |
| 5. `text/auto_size/*`, `duplicate_font` | not fitted | their pictures are byte-identical before and after |

## Before and after (same box, graphics)

Before = clean `f774a516` in a second worktree (the CI results at `ae76aa8f` give the same). After = this patch merged with `ae76aa8f`, at `-O2`, the graded level.

| row | before | after |
|---|---|---|
| `from_gnash/actionscript.all/TextFormat-v7` | ruffle_matched, 136 of 174 lines | **pass** |
| `from_gnash/actionscript.all/TextFormat-v8` | ruffle_matched, 136 of 172 | **pass** |
| `avm2/edittext_device_transform_layout` | ruffle_matched, 8 lines off | **pass** |
| `from_shumway/flash_text_TextField2` | ruffle_matched, 9 of 18; picture pass (250 of 250) | **pass**; picture unchanged |
| `from_shumway/flash_text_TextField` | ruffle_matched | ruffle_matched (Arial) |
| `regression/avm1_textfield_layout_v6`, `_v7`, `_v8` | fail: 22 layout lines and `clip member` off in each | **pass**; `_v8` also its picture |

## What Flash does, and where it is now

1. **`TextFormat.getTextExtent`** (`action.c` `textFormatExtentFontId`, `ng_shared.c` `ng_getTextExtent`). The name lookup missed fonts that another movie exports, so `dejafont` fell through to the device face.
   With the right face the goldens also need: the width argument is the field's, gutters included; ascent and descent are whole twips; below SWF 8 all six numbers are cut to whole pixels; and from SWF 8 a
   26 px word is cut in 26 px of room. That last twip rests on one word ("new"); fields do not have it (`avm2/edittext_wordwrap_word`), so it is limited to `getTextExtent`.
2. **SmallText fonts at SWF 7 and up** (`ng_outline_advance_twips`): an advance is cut to twips, then rounded up to a pixel. The old rule rounded the exact value up, one pixel too many when the excess was under
   a twip (12 px "H", 9.02 px). It now also holds for `autoSize`, wrapping and `getTextExtent`, and for the painter at HIGH (`tag.c` `textfield_glyph_render_cb`; switch `-DTF_NO_SMALLTEXT_PEN`). FP32's picture
   `tf_v8.lnx.png` differs from ours in 1,995 channels with it and 2,274 without; what is left is the device text, which we do not draw for a declared face. **LOW is unchanged.**
3. **Caret room** of an input field with `autoSize` (`ng_caretRoomTwips`, `avm2_text.c` `layout_caret_room`): a quarter of the line height. It replaces the constant of 2.5 px and the fit of
   s32 w1-gnash-textfield; it gives 3.45 for a 13.9 px line, 2.5 for 10 px, and in device text 4 for 14 px and 3 for 12 px. A `type` set after `autoSize` does not resize the field (ours was already right).
4. **Words cut by characters** (`ng_wrap_count_lines`, `ng_computeScrollMixedFont`, `tf_ww_wrap_line`, AVM2 `wrap_line`): from SWF 8 the trailing spaces stay on the word's last line; a cut that uses up the text
   starts no further line; below SWF 8 one trailing space may hang over the edge.
5. **Declared device faces** (`ng_line_metrics_twips`): ascent and descent are rounded to the nearest pixel one by one. FP32 on Linux rounds the ascent up, which would give 13 instead of the golden's 12 in Noto Sans; the goldens win.
6. **Embedded `createTextField` fields** have a default leading of 0, not 2 px. A centred `autoSize` field loses the odd twip of its width.
7. **AVM2 right alignment** (`lc_fixup_line`): embedded text ends one twip short of the gutter.
8. **AVM2 `width =`** (`avm2_text_set_width_px`, `et_line_layout`, `avm2_text_frame_layout`): `numLines`, `getLineText` and `getLineLength` keep reading the old lines until `textWidth`, `text =` (the same text too)
   or the end of the frame lays the field out.
9. **`getLineMetrics`** gives the leading of the line's first span; the hit tests keep the largest.
10. **`clip._parent = x`** is stored on a clip as on a text field (`actionSetMember`, `actionGetMemberImpl`). Not text, but one line of each probe needs it, and Flash answers the same at SWF 6, 7 and 8.

## Refuted on the way

- **"The field wraps `FIRST LINE` after two letters"** (brief, item 3). The narrow wrap is right: Flash's picture of the row shows it. Flash's trace reads the old, wide lines because nothing had laid the field out yet.
- **"`TextFormat-v7`/`-v8` are device-font rows"** (register, line 57). The font is Bitstream Vera Sans, imported from `Dejagnu.swf`.
- **My own first forms of rule 9.** The first used the first span's leading for the whole layout. It broke the pictures of `avm2/edittext_get_line_index_at_point` (an exact Flash golden) and `edittext_get_char_index_at_point`. Both are back to 0 outliers. The second gave an empty last line the leading of the line above (`avm2/edittext_line_metrics`). Fixed.
- **My own first form of rule 8** did not lay out for `text = text`. It broke `avm2/edittext_wrap_breaks`. Fixed.

## Price of the right-alignment rule, by name

A counter in the AVM2 branch that shifts right-aligned embedded text, run over the 89 AVM2 text and font rows whose SWF has an embedded font and the word `right`, fired in eight. Only the first row changes.

| row | trace | pixels |
|---|---|---|
| `avm2/edittext_device_transform_layout` | rm to **pass** | no picture |
| `avm2/edittext_autosize_align` | pass, no lines | identical |
| `avm2/edittext_getcharboundaries` | pass, 172 of 172 | no picture |
| `avm2/edittext_align` | pass, 60 of 60 | no picture |
| `avm2/edittext_margins`, `edittext_tab_stops`, `edittext_underline` | pass | no picture |
| `text/text_caret_placement_align` | pass | no picture |

The AVM1 painter did not get the twip: no AVM1 golden or capture asks for it.

## Checks

The runs used `--mode=graphics` in two lanes, with a few single tests beside them. The wide sweep used `-O0` to keep it short; the headline rows were run again at `-O2`, with the same results.

- **Sweep of the text rows the SWF scan can reach**, final code merged with `ae76aa8f`: 102 `avm1`, 138 `avm2`, 61 `from_gnash`, 16 `from_shumway`, 38 `visual`, 12 `text`, 11 `fonts`, 73 `regression`
  (the three new ones included), and the 39 `__fpN` variants of the gnash rows (run on the merge with `4b277e1c`, five commits earlier). Against the CI results committed at `ae76aa8f` (status, matching lines and picture outliers of each row), **only the rows of the ledger below differ**. No loss.
- **The 35 other AVM1 rows whose SWF names `_parent`** (23 `avm1`, 9 `from_gnash`, 3 `from_shumway`), for rule 10: none differs.
- **`regression` suite**: the 73 text rows, all pass, pictures included. The rest of the suite has no text by the scan and was not run.
- **Render comparison**, 100 tests, 149 pictures, `render_canary.py`, `f774a516` against the final code before the merge: the 53 members of the standing set that draw text, 4 members that do not, and 43 more text rows. **148 identical, 1 differs**:
  `from_gnash/misc-ming.all/Video-EmbedSquareTest`, 1,818 to 732 channels from its golden (SmallText pens at HIGH; still over its limit). The other members of the standing set draw no text field and were not run.
- **No-graphics** (same earlier merge): the four headline rows, the three fixtures, `edittext_wrap_breaks` and `edittext_line_metrics` pass.
- **New canary member**: `regression/avm1_textfield_layout_v8`. No member drew an embedded SmallText field at HIGH.

## EXPECTED-FLIP LEDGER

**Trace**

| row | from | to |
|---|---|---|
| `from_gnash/actionscript.all/TextFormat-v7` | ruffle_matched | pass |
| `from_gnash/actionscript.all/TextFormat-v8` | ruffle_matched | pass |
| `avm2/edittext_device_transform_layout` | ruffle_matched | pass |
| `from_shumway/flash_text_TextField2` | ruffle_matched | pass |
| `regression/avm1_textfield_layout_v6`, `_v7`, `_v8` | new | pass |

Stays `ruffle_matched`, more lines right: `from_gnash/actionscript.all/TextFormat-v8__fp9`, 136 to 160 of 172. Its golden records Flash Player 9, which cuts `getTextExtent` differently; it cannot pass together with `-v8`.

**Pixels**: no status change. `from_gnash/misc-ming.all/Video-EmbedSquareTest` fail (1,818) to fail (732). New: `regression/avm1_textfield_layout_v8` pass (1,995 of 2,100).

## Not finished

- `flash_text_TextField`: needs a face with Arial's metrics. **Completion:** ship one with the row (see the leads), or accept it as a device-font row.
- The members that force the AVM2 layout: only what the goldens show is implemented. **Completion:** oracle request 1.
- The twip of `getTextExtent` at SWF 8 rests on one word. **Completion:** oracle request 2.

## New unclaimed leads

- **Device text of a declared face is not drawn** in an AVM1 field made by `createTextField` without a font name (`regression/avm1_textfield_layout_v8`: 1,995 channels).
- **`clip._parent = x` through a path or a bare name** inside the clip was not changed; only member access was captured.
- `regression/avm1_textfield_layout_v8` can take a tighter budget once the device text is drawn.
- `from_shumway/flash_text_TextField` could become a `flash_fixes` toml entry with a shipped face that has Arial's metrics (Liberation Sans is OFL 1.1), as the new fixtures do for Times New Roman.

## LOCAL ORACLE REQUESTS

1. **Which AVM2 members lay a field out after `width =`**: `getLineOffset`, `getLineIndexOfChar`, `getLineMetrics`, `maxScrollV`, `height`, `getCharBoundaries`. One field per member, wide then narrow, then read the member and `numLines`. Until then only the three captured members answer from the old lines.
2. **`getTextExtent` at SWF 8 with a width that fits a word exactly**, for several words and sizes, embedded and device: is the one twip real for every word?
3. **SmallText in AVM2 and in DefineFont3**: `textWidth`, `getLineMetrics` and a picture of one 12 px line. We round in AVM1 only.
4. **A HIGH picture of embedded SmallText fields that do not overlap**, left, centre and right, plus a wrapped one: it would grade the pens without the device text.
5. **AVM2 `"llo  w"` in a 10 px field** at SWF 8 and up, `numLines` and `getLineText` of every line: the AVM2 half of rule 4 follows the AVM1 capture.
6. **Ascent of device text** on Windows for faces whose ascent has a fraction under one half: Linux rounds up, the goldens round to nearest.
