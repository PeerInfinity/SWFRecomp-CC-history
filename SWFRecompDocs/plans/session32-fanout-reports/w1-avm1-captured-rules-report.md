# w1-avm1-captured-rules: five AVM1 rules captured in Flash Player 32

NEW files (all under `ruffle-tests/tests/swfs/regression/`):

- `avm1_hittest_strokes/`: `create_test_swf.py`, `output.txt`, `test.swf`, `test.toml`
- `avm1_pen_rounding/`: `Test.as`, `output.txt`, `test.swf`, `test.toml`
- `avm1_button_members_swf6/`, `_swf7/`, `_swf9/`: `output.txt`, `test.swf`, `test.toml`; `_swf8/`: the same and `Test.as`
- `avm1_button_rewind_{over,two,named,hitonly}/` and `avm1_button_rewind_{over,two,named,hitonly}_control/`: `output.txt`, `test.swf`, `test.toml`
- `avm1_two_frame_loop_rate/`: `output.txt`, `test.swf`, `test.toml`

Changed: `action.c`, `tag.c`, `swf_core.c` (runtime only, no recompiler change). **Two changed files are not in the patch**, whose scope is the source and fixture directories: `ruffle-tests/tests/swfs/regression/README.md` and `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`. Take them from the branch. The patch is made with `--binary`, so it carries the SWFs.

## Verdicts

| # | item | verdict |
|---|---|---|
| 1 | `hitTest(x, y, true)` on strokes | **GO**, 291 of the capture's 298 lines (136 before); 7 open |
| 2 | bounds of drawn paths | **GO**, every line |
| 3 | rewind over a button | **GO**, all 8 captures; only the named button was wrong |
| 4 | members of a button | **GO**, all four versions |
| 5 | two-frame loop at double rate (no-graphics) | **GO** |

**Dispatch both modes**: `swf_core.c` is no-graphics only.

## Before and after

Clean `origin/master` (`da00181c`) against the patch, same box, both modes.

| `regression/` row | graphics before | graphics after | no-graphics before | no-graphics after |
|---|---|---|---|---|
| `avm1_hittest_strokes` | output_mismatch | **pass** | output_mismatch | **pass** |
| `avm1_pen_rounding` | output_mismatch | **pass** | output_mismatch | **pass** |
| `avm1_button_members_swf6`, `_swf7`, `_swf8`, `_swf9` | output_mismatch | **pass** | output_mismatch | **pass** |
| `avm1_button_rewind_named` | output_mismatch (`instance2`) | **pass** (`instance3`) | output_mismatch | **pass** |
| `avm1_button_rewind_over`, `_two`, `_hitonly` and the four `_control` rows | pass | pass | pass | pass |
| `avm1_two_frame_loop_rate` | pass | pass | output_mismatch (11 frame scripts in 6 ticks) | **pass** (6) |

The full captured stroke movie, in graphics: 136 of 298 lines before, 291 after.

## EXPECTED-FLIP LEDGER

- **Trace, existing rows: none**, in either mode.
- **Trace, new rows: 15, all pass in both modes** (the rows above).
- **Pixels: none.** No new fixture has an image comparison.
- Not run here: `from_shumway`, the AVM2 suites and the other small categories (their mirrors were not downloaded). If the no-graphics leg moves a row of a looping movie, item 5 is the first suspect.


## What changed

### 1. Strokes (`action.c` `drawingCmdStrokeHitTest`, `htStroke*`)

The point goes to a whole stage pixel, a half to the even one, as for fills. The stroke is then the shape Flash paints at HIGH:

- A horizontal or vertical segment up to 3 px wide is a band of whole pixels: `[L, L + W)` with `L = floor((E - 2W + 2) / 4)` and `E` its position in quarter px. A wider one is a rectangle on the quarter-px grid. This gives every straight, square and filled line of the capture.
- Any other segment is its outline, tested at an offset of (-10, 6) twips from the point (`HT_SLANT_DX` / `DY`). **This pair is fitted.** All captured slants run 2:1, so they fix the offset only across that slope. The pair also has to miss a 1.8-px 45-degree stroke in gnash `DrawingApiTest` line 261; the offset of the thick closed outlines, (-5, 8), hits it. Other slopes are not covered.
- The clip's bounds on the quarter-px grid gate the result.

It replaces the hairline distance test and the test on line triangles. The four timeline-shape lines were already right.

**Open: 7 lines**, slanted and curved strokes whose edge passes within a quarter px of the point: `slant w3`, `curve w3` and `curve w5` top and `slant w10` bottom at (200, 200); `slant w2` bottom at (200.25, 200.35); `slant w10` and `curve w10` top at (200.5, 200.6). No outline on the quarter-px grid gives them all: the 2-px slant is hit at (200, 201) with the clip at (200.25, 200.35), and not with it a quarter px further right and down. I tried plain outlines at several offsets, with and without rounding the path, and the row walk that LOW uses; none removes them. I did not fit a rule to them.
*Completion:* request 1.

The fixture is therefore a rebuilt movie without those 7 scans. It was not itself run in Flash; `create_test_swf.py` lists them in `OPEN`.

### 2. Bounds (`action.c` `drawingBoundsTo`, `drawingCurveExtreme`)

- A line adds half of its width, and the width is first cut to whole px: 9.33 px adds 4.5 px.
- A curve counts by its true extreme, not by its control point.
- **Both hold from SWF 8 only.** Below it a line adds its whole width and a curve counts by its control point: gnash `DrawingApiTest` lines 154, 172 and 201 (SWF 6, Flash golden) need `xMin` 18 for a control point at 20 with a 2-px line. The capture has no stroked curve, so the other reading (a *stroked* curve counts by its control point at every version) is still possible: request 2.
- That extreme is computed in Flash's 16.16 arithmetic, and it matters: `t` and `t²` go to the nearest 1/65536, and each term of `p0 + 2t(c - p0) + t²(p0 - 2c + p1)` is rounded on its own, half away from zero. With anchors 0 and 2 twips and the control point at 400 twips, Flash answers 202 where the true extreme is 200.5. Found by fitting; it gives every curve line of the capture.
- Pen coordinates are still cut toward zero. The AVM2 rule was not copied.

### 3. Rewind over a button (`tag.c` `ng_rewind_take_instance_number`)

A named button returned early and took no number for its children. Now the button's own number depends on its name, and the children's numbers do not.
We read the children of the state that the button *shows*, which is UP unless the pointer is on it. A rewind while the pointer is over a button is not captured. Nested buttons are not either.

### 4. Members of a button (`action.c` `buttonMemberIsAccessor`)

`tabIndex` at every version, and `blendMode`, `cacheAsBitmap`, `filters` and `scale9Grid` from SWF 8, are accessors of `Button.prototype`. The written value now sits in a DontEnum slot of the button, so:

- `hasOwnProperty` is false, and `delete` returns false and keeps the value;
- `for..in` lists the name where the prototype has it;
- `scale9Grid` ignores a value that is not an object.

Below SWF 8 the four were already right. The enumeration code itself is untouched (`w1-global-builders`).
Not captured: `scale9Grid` with a real `Rectangle` (we store it), and whether a bad `filters` value keeps an earlier non-empty array (we clear it, as on a clip).

### 5. Two-frame loop (`swf_core.c`)

When clips of later frames are still on the stage, the wrap to frame 1 is an implicit goto. The no-graphics build ran that goto, frame 1's script included, at the end of the last frame's tick. So every such loop was one tick short, whatever its length; two frames only show it most. `swf.c` had already moved the replay to the next tick; `swf_core.c` now does the same (`ng_naturalWrapNeedsRewind`, `ng_beginNaturalWrap`, `ng_endNaturalWrap`).
The golden is a capture that session 31 already had, of that very movie, three loops long.

## Checks

| check | graphics | no-graphics |
|---|---|---|
| Existing rows run: every AVM1 `hittest*`, button, `goto`, loop, drawing, bounds, stroke, tab-order, rewind and version-gating row of `avm1`, `from_gnash` and `regression` | 223, all as in the committed CI results (status and matching lines) | 223, the same |
| Other rows whose SWF draws or calls `hitTest` | 25, the same | not run |
| Other rows that loop: `avm1`, and gnash `displaylist_depths`, `action_order`, `init_action`, clip lifetime | not run (`swf_core.c` is not in that build) | 55, the same |
| Render canary, before against after: the 57 AVM1 members whose mirrors I had | 80 of 80 PNGs identical | |

- The `regression` suite is covered by its 98 rows in the first line (15 of them new), not by a full run.
- `avm1/movieclip_hittest_shapeflag` stays at 334 of 338 lines: the four accepted font-outline lines.
- gnash `DrawingApiTest` (93 of 93) caught two errors in my first version, both at SWF 6; both are fixed. It is the best guard for this code.
- In no-graphics, about 90 `goto`, loop and tab-order rows ran before those last two fixes, which touch only stroke hits and curve bounds.
- Two rows failed once because two of my own runs shared their build folders. Rerun alone, they pass.

## New unclaimed leads

- **Strokes with round or square caps, and joins**, are not in the capture. The code gives them the shape of the painted stroke. The capture used no caps and miter joins.
- **AVM2 `hitTestPoint` on thin strokes** is still marked unverified in `RUFFLE_VS_FLASH_DIFFERENCES.md`. The AVM1 bands may hold there too.
- **`drawingSegDistHit` is gone**, so its row in `SWFModernRuntime/third_party/ruffle/README.md` names a function that no longer exists. I left the row: `THIRD_PARTY_NOTICES.md` quotes the audited total.
- **A clip's own four SWF 8 members and `delete`**: this capture is about buttons. A clip still stores `cacheAsBitmap`, `filters` and `scale9Grid` as ordinary own members. Not checked against Flash.

## LOCAL ORACLE REQUESTS

1. **`avm1_hittest_strokes` with more slopes.** The same scans for a 1:2, a 45-degree and a 135-degree line, widths 1, 2, 3 and 10, and a 1.8-px stroke (width 6 in a clip at `_xscale = _yscale = 30`), clip at (200 + k/4, 200 + j/4) for k, j = 0..3. *Decides:* the offset of slanted strokes across every slope, and the 7 open lines.
2. **`getBounds` of a stroked curve at SWF 6, 7 and 8**: `lineStyle(2); moveTo(80, 180); curveTo(20, 200, 50, 250)`, with and without `beginFill`. *Decides:* whether the control point counts by version (as implemented) or because there is a stroke.
3. **A rewind while the pointer is over a button** whose OVER state has two unnamed clips and whose UP state has one. It needs mouse input, which the oracle does not have today. *Decides:* whether the state shown counts or always UP.

Upstream Ruffle SHA: `download_tests.sh` reported `8ac301c9348f11229d988b301eec4727d758e2fe`.
