# w1-gnash-textfield: gnash `TextField-v6`, `-v7`, `-v8`

**GO. 6 rows flip `ruffle_matched` → pass; the other 9 record older players and cannot pass.** All causes in the table are fixed, both metric lines included.

New files (none is a source file):
- `SWFRecompDocs/plans/session32-fanout-reports/w1-gnash-textfield/create_probe.py` (writes `probe_v6.swf`, `probe_v7.swf`, `probe_v8.swf`; SWFs are gitignored there, so run it)

Changed: `action.c`, `ng_shared.c` (both in the patch); `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at EOF, on the branch but not in the patch).
Mirrors: Ruffle `8ac301c93`. The baseline code equals the last graded code (`5922d822e`).

## Expected-flip ledger

| Row (`from_gnash/actionscript.all/`) | master | patch | golden |
|---|---|---|---|
| `TextField-v6`, `-v7`, `-v8` | ruffle_matched | **pass** | `output.fp13-17.txt` |
| `TextField-v6__fp13`, `-v7__fp13`, `-v8__fp13` | ruffle_matched | **pass** (same golden file) | `output.fp13-17.txt` |
| `TextField-v{6,7,8}__fp9`, `__fp14` | ruffle_matched | ruffle_matched | `output.fp9-14.txt` |
| `TextField-v{6,7,8}__fp16` | ruffle_matched | ruffle_matched | `output.fp16.txt` |

Pixel axis: no change expected. Both modes the same. No row is expected to be lost.

What the 9 rows record: `super()` rebinding a `this` that is not a TextField (`TextField.as` 1289, 1295, 1299) answers differently in players 9/14 and 16
than in 13/17. They keep 4 (`fp9`, `fp14`) or 2 (`fp16`) lines, summary lines included, all of which Ruffle misses too.

## Before / after on this box (lines that differ from the row's golden, graphics)

| Row | before | after |
|---|---|---|
| `TextField-v6` | 13 | 0 |
| `TextField-v7` | 13 | 0 |
| `TextField-v8` | 12 | 0 |

## Causes and fixes

| `TextField.as` | Rule | Where |
|---|---|---|
| 811, 816 | A reference to a destroyed character has the type of the live one at its path, else `movieclip` | `actionTypeof` |
| 848, 853 | A text field has no `getBounds`, but one a script gave it works | `tfBorrowedMethodKind`, `tfWorldMatrix`, `tfPushBounds` |
| 1115, 1117, 1128, 1130 | `replaceSel()` does nothing; below SWF 8 neither does `replaceSel("")` on a range | `replaceSel` arm of `actionCallMethod` |
| 1199 | `_parent` is not settable, so writing it on the root makes a variable, which reads then find | `pushRootParentVar` |
| 1016, 1020 | An input field with `autoSize` is wider, for the caret | `tfInputAutoSizeWidth`, called by `applyAutoSize` |
| 972 (SWF 8) | A word broken by characters keeps its trailing space on its last line | `ng_hang_spaces_after_break`, in both wrap walkers of `ng_shared.c` |

A seventh bug turned up on the way: `extractTextFieldParams` (autoSize and the scroll properties) always measured a `createTextField` field in the builtin
face, while `textWidth` used the default face the test declares. Both now use `tfDefaultDeviceFontId`. The corpus hides it, because the declared face is Noto too.

## Premises of the brief that were wrong

- **"Bounds undefined after a huge resize"**: the size plays no part. The test copies `MovieClip.prototype.getBounds` to `TextField.prototype` (line 36) and we refused every text field.
- **"replaceSel on a stale range"**: the range is current. Flash ignores the call.
- **"The two width lines are font metrics"**: neither needed a metric change. 60 against 63 is the missing caret room; 9 against 10 is a wrap rule (`"o "` is 7 + 3).
- **`trace-provenance` calls these rows untestable.** Its FP32 captures are usable: only the font-dependent lines differ, so every other rule above is FP32 behaviour.

## The caret width: how sure it is

My first rule (3 px for the caret on device text) passed all three rows and was **wrong**. The FP32 captures were made with Times New Roman instead of Noto Sans, so I
ran the same test with Liberation Serif, which has the same advances, and compared with the capture. That rule gives 55 there; FP32 says 56. The rule in the patch
(2.5 px, unrounded advances, rounded to a whole pixel) gives 63 and 56.

It is fitted to those two values and nothing is held out. "Floor of the exact sum" fits them as well. The 2.5 px itself comes from a Flash golden for embedded
fonts in AVM2 (`avm2/edittext_autosize_height_input`); for AVM1 embedded fields it is unverified. Dynamic fields are unchanged.

The hanging space fits both captures (10 and 9), but only the Noto one tells the rules apart: in Times New Roman the answer is 9 either way.

After the patch the replay with Liberation Serif differs from FP32 in one line, `textHeight` (13 against 14).

## Gate

"Before" is the committed CI result of record (same code), so only the headline rows and the canary have a local before leg. Rows: every gnash `TextField*`, `TextFormat*`,
`Selection*` and `MovieClip-v*` row, AVM1 `edittext_*`, `textfield_*` and relatives, the text fixtures of `regression/`, and every other movie in those three
suites that uses `replaceSel`, a `getBounds` next to `createTextField`, or an input field with `autoSize`.

| Check | Rows | Unchanged | Flips | Lost |
|---|---|---|---|---|
| graphics (27 gnash, 80 avm1, 66 regression) | 173 | 170 | `TextField-v6`, `-v7`, `-v8` | 0 |
| no-graphics, same rows | 173 | 170 | the same three | 0 |
| image verdicts in the graphics run | 18 | 18 | none | 0 |
| canary, before against after, md5 | 34 tests, 46 renders | 46 identical | none | 0 |

- The four rows that stay `ruffle_matched` keep their line counts (`TextFormat-v7` 38, `-v8` 36, `TextFieldTest` 1, `edittext_onscroller` 8).
- The canary ran on the 32 standing members the patch can reach (AVM1 with an edit text) plus `fonts/device_font_name_case` and
  `text/text_caret_placement_translated_bounds`. The other 210 were not run: 92 are AVM2, 82 AVM1 without a text field, and 36 are `avm2/` rows I did not download.
- The `__fpN` rows were compared by diffing our output with each golden and with `ruffle_subset_match`, the runner's own test for `ruffle_matched`.
- Master moved during the work. The gate and the canary ran on `da00181c6`; the branch is merged with `6d130077c`, where these were run again: the three headline rows in both
  modes, `TextField-v5`, `Selection-v8`, `TextFormat-v8`, `MovieClip-v8` and two regression fixtures. All as expected.
- `categories=full` is not needed: no recompiler or AVM2 change.

## Not finished

- **The renderer's own wrap** (`tf_ww_wrap_line`, `tag.c`) still puts the hanging space on a line of its own, so painted lines can disagree with `textHeight` when a word is broken
  by characters and followed by a space. No capture shows the painting. Completion: probe request 2, then the same helper there.
- **AVM2 wrap** (`avm2_text.c` 3835) has the same gap for the same reason; not touched (sibling `w1-device-text`).
- **Setting `type` after `autoSize`** does not resize the field here; what Flash does is unknown (probe request 1).

## New unclaimed leads

- A word-wrapped field whose only word is broken by characters counts one line too many: `textHeight` of `"o"` in a 10 px field is 34, two lines (seen in the probe, SWF 8, older than this patch).
- `textHeight` of device text in Times New Roman: 14 in FP32, 13 here. Rounding ascent and descent to pixels separately gives 14 (10.7 → 11, 2.6 → 3), but the
  Noto golden's 12 does not follow from that. `misc-mtasc.all/TextFieldTest` has the same question (18 in FP32, golden 17.05).
- `trace-provenance` rows marked "untestable: device-font metrics" can be checked by swapping the test's `.ttf` for Liberation Serif and comparing with the FP32 capture.

## LOCAL ORACLE REQUESTS

Build first: `python3 SWFRecompDocs/plans/session32-fanout-reports/w1-gnash-textfield/create_probe.py`. All direct mode, 10 frames.

1. **FLASH: `probe_v6.swf`, `probe_v7.swf`, `probe_v8.swf`, trace.** The `*_input_*` against the `*_dynamic_*` widths settle the caret rule for device and embedded fonts; `late` says
   whether a type change resizes; `wrap [...]` gives `textWidth` and `textHeight` of broken words; `replaceSel`, `root` / `clip`, `bounds` and `typeof` check the other rules
   (`undefined` and `null` arguments, a scaled and a rotated field, `_parent` on a child clip).
2. **FLASH: `probe_v8.swf`, image of the last frame, `--screen`.** How the `wrap` fields paint: is there an empty line after a broken word?
