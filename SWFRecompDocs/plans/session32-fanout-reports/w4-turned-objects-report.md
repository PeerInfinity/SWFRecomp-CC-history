# w4-turned-objects: turned (3D) objects that Flash draws differently (s32, wave 4, implementation)

Slot branch `fanout/w4-turned-objects`. Patch: `w4-turned-objects.patch`, against `origin/master` `5ca59214`. All measurements are against `7201a51d`; the commits between them hold only test results and README counts.
**Grade with `categories=full` and `images=true`, and add the no-graphics leg:** the trace rules and `BitmapData.draw()` run there too. No recompiler change, no `--recompile` needed.

## Verdicts

| Group | Verdict |
|---|---|
| Bounds rounding (all "c" lines at LOW) | **GO, done.** At LOW the corners go to whole pixels before the box is taken, at HIGH to quarters. It is a rule of LOW only |
| Projection on the object, and on a turned parent (6, 9) | **GO, done.** Every variant is right |
| Trace under a projection (6 to 9) | **GO, done.** Flash uses one eye until the first frame is drawn and the picture's eye after it |
| Turned mask on a turned object, flat mask on a split container (5, 16, 24) | **GO, done** |
| `draw(container, matrix)` (21, 26) | **GO, done** |
| Filter and mask on one object (3) | **GO, done** |
| `scrollRect` sizes in the trace (18 to 20) | **Premise refuted.** Those numbers have nothing to do with the `scrollRect`; see "Refuted" |
| Far side of a container's flat bitmap | **GO, done** (new find): explains nearly all that was left at LOW |
| A filter on the mask of a turned object (`turned_vary` 35) | **HOLD.** One cell, 241 px. Mechanism below |

No corpus row is expected to flip.

## New files

- `ruffle-tests/tests/swfs/regression/avm2_turned_more_high/`, `avm2_turned_more_low/`, `avm2_turned_vary_high/`, `avm2_turned_vary_low/`: `test.swf`, `test.toml`, `output.txt`, `output.expected.png` each
- `w4-turned-objects/strip_said.py` beside this report: makes the fixtures' SWFs from the captured ones
- this report and `w4-turned-objects.patch`

**Changed, in the patch:** `avm2_display.c`, `avm2_bitmap.c`, `render_webgpu.c`, `avm2_globals.h`, `render_canary_tests.txt` (beside the other turned rows), and `regression/avm2_turned_layers_low/{test.swf,output.txt}`.
**On the branch, not in the patch** (take them from the commit): `regression/README.md`, `RUFFLE_VS_FLASH_DIFFERENCES.md` (the s32 turned section), `PROJECT_STATE.md` §2 item 3.
The patch holds binaries (`git diff --binary`): apply it with `git apply`, or take the fixture directories from the commit.

## Before and after (same box, `--mode=graphics`, lavapipe)

Before = clean `origin/master`. Pictures: pixels off by more than 16, then channels over 16 / over 64.

| Test | Trace before | after | Picture before | after |
|---|---|---|---|---|
| `avm2_turned_more_high` | 9 lines wrong | pass | 23,784 px, 59,264 / 39,774 | 286 px, 359 / 0 |
| `avm2_turned_more_low` | 23 lines wrong | pass | 22,598 px, 55,593 / 38,932 | 60 px, 163 / 142 |
| `avm2_turned_vary_high` | 11 lines wrong | pass | 59,364 px, 155,534 / 109,225 | 419 px, 744 / 54 |
| `avm2_turned_vary_low` | 12 lines wrong | pass | 54,997 px, 143,291 / 106,079 | 249 px, 505 / 154 |
| `avm2_turned_layers_high` | pass | pass | 418 / 2 | 371 / 2 |
| `avm2_turned_layers_low` | pass | pass (shorter golden, see below) | 66 / 49 | 60 / 39 |

(The trace lines are counted without those of `turned_more` 18 to 20 and `turned_vary` 36 to 41, which the fixtures leave out.)

What is left, in px. `more` HIGH: 0 has 47, 1 has 37, 2 has 44, 4 has 44, 10 has 58, 15 has 56, all antialiasing of edges (max 52). `more` LOW: 25 has 37 (a `GlowFilter` on the child in `draw()`), 10 has 13, the rest 1 or 2.
`vary` HIGH: 35 has 241, 27 has 57, 26 has 44, 19, 24, 25, 33 and 34 have 10 to 20. `vary` LOW: 35 has 246, three others 1.

## The rules, and how each was checked

"Fit" = the cells the rule was read from, "checked on" = the cells I expected to come right with it, before I ran them. These are weaker than blind tests: I had looked at Flash's pictures and
traces of both probes before I wrote the rules, and the `draw()` and mask rules were read off both. The eye at LOW was read from `turned_vary` 2, 4 and 5; the other 13 lines are its check.
Two rows outside both probes, `avm2_turned_text` and `avm2_turned_layers_high`, are an independent check of the container rule: both moved closer to Flash.

| Rule | Fit | Checked on | Result (px over 16) |
|---|---|---|---|
| The object's own projection counts for it. The centre is a point of the stage through the 2D matrices of the chain, and an object with a 3D property has none | more 6, 9 | vary 0 to 8, 11 | 34,038 px before, 0 after at HIGH |
| `draw()`'s matrix does not reach a turned child | more 21, 26 | vary 12 to 16 | 13,197 before, 0 after |
| Turned mask (or a mask in something turned) on a turned object: not drawn | more 5, 24 | vary 20, 21, 23, 28 | 7,911 before, 0 after |
| A turned object paints nothing into a flat mask | vary 22 | none | one cell |
| A container split into several bitmaps is not masked | more 16 | none | one cell; 15 and vary 24 to 27 are its controls and did not move |
| The mask moves by the filter's reach at the left and top | more 3 | vary 30 to 34 | 2,206 before, 23 after. The rival rule (reach left out of the projected box too) was tried and fails: 2,160 |
| Two transparent texels on a container's far side, three on a `Shape`'s; the lower texel in a tie | more 21 to 26 LOW | vary 12 to 17, 36 LOW, `turned_layers` 14, 15 | 518 before, 0 after, and `turned_layers_low` got better. A plain bias of the lookup was tried first and fails: it breaks `turned_layers` 14 and 15, where a `Shape` is turned |
| Eye before the first frame: 500 px, (250, 250); at LOW counted in quarter pixels | w2's rule at HIGH; vary 2, 4, 5 at LOW | more 6 to 9, vary 0 to 11, trace | HIGH: every line exact. LOW: boxes and `localToGlobal` exact, `globalToLocal` within two twips |
| Eye after the first frame: the picture's | more, lines "c 11" to "c 14" | none | four lines |
| Size of a turned object in a turned one: without perspective | more 9 | vary 6 to 9 | exact |

`globalToLocal` at LOW is off by one or two twips in 7 of 16 lines (for example -670.1 against our -670). Flash's float32 is the likely cause; I did not find its order of operations. The two LOW rows accept 0.11 px for that point only.

## Refuted

- **"The size and bounds of a turned object with a `scrollRect`" (18 to 20).** `turned_more` traces cell 18 twice, before and after it sets the `scrollRect`, with the same numbers. All of these lines, and `turned_vary` 37 to 41, fit
  the default projection seen from an eye at (36, 36) with half a width of 36 px. They are the lines that ask for the **default** projection **in the constructor**. The direct capture of `turned_layers` does the same with the stage's own eye,
  and so do the "c" lines of `turned_more` one frame later. So it is what the picture wrapper (`run_image.py`: the SWF is a child of a `Loader`) does to a SWF that is still being built, not a rule for a SWF that runs as the root.
  The fixtures' SWFs have those calls removed (three bytes each, replaced by pops), and their goldens are the recorded lines without them. The pictures are untouched. The real `scrollRect` finding is in the "c 26" to "c 28" lines: it does not count.
- **"Bounds that are 1 px too large on one side in many cells"** is only at LOW. At HIGH the "c" lines were right already, but for the cells above.
- **The golden of `avm2_turned_layers_low`** had its trace from a run at HIGH. Its lines 0, 1, 12, 16, 17 and 19 cannot be right at LOW. I rebuilt its SWF from `make_swf.py` without lines 0 to 19; lines 20 and 21 stay. The picture is the same scene.

## What the patch does

- `avm2_display.c`, trace: `xf3_eye_of` (both eyes, `unit` for LOW), `pp_center_space`, `xf3_project` (grid), `m3d_bounds_node`, `m3d_size_px`, `scroll_rect_counts` (one place that says whether a `scrollRect` counts; used by bounds,
  matrices and hit tests). `pp_drawn` in the display object is latched with the `scrollRect` in `avm2_commit_scroll_rects`.
- `avm2_display.c`, picture: `avm2_eye_own`, `avm2_mask_is_turned`, `avm2_holds_turned` and the mask arms of `avm2_render_node`; `flat_far`; the filter's reach in `avm2_turned_layer`.
- `avm2_bitmap.c`: `bd_base_set`, `bd_3d_child`; one early return in `bd_draw_shape_walk`. `render_webgpu.c`: three lines at the end of the matrix in `turned_quad_params`, LOW only.
- **Siblings:** a trial merge with `origin/fanout/w3-pixel-tail` has no conflict in any source file. Its two conflicts (`render_canary_tests.txt`, `RUFFLE_VS_FLASH_DIFFERENCES.md`) are there against clean master too.

## Checks

- **Gate and canary** (`render_canary.py`, clean master against this branch): every mirrored SWF was inflated and searched for `rotationX/Y/Z`, `matrix3D` and `perspectiveProjection` (88 rows, 84 without the new ones), and for a
  bare name `z` (83 rows); with them the AVM2 members of the standing canary that mask, filter, scroll, blend, cache or draw. 202 tests, 99 pictures: **no status changed on either axis**, 96 pictures identical by md5, 3 moved
  (`avm2_turned_layers_high`, `_low`, `avm2_turned_text`). The only trace that moved is `avm2_turned_layers_low`, whose SWF changed.
- **Not run:** the rest of the standing canary, and rows of `from_avmplus`, `import_assets` and `audio` (not downloaded). The new code needs an object with a 3D property, or a projection set by a script, to do anything.
- **Regression rows near the change:** `avm2_rotation3d`, `avm2_turned_{query,container,paint,text}`, `avm2_turned_bitmap_{high,low}`: pass. `avm2_turned_text`: 5,527 to 5,523 channels over 16, 125 over 64 as before, moved by at most 4.
- **No-graphics:** the four new rows, both `avm2_turned_layers_*`, `avm2_turned_query`, `avm2_turned_container`, `avm2_rotation3d`, `avm2_bitmapdata_draw_filtered` pass.
- **AddressSanitizer** (leak check off) on `avm2_turned_more_high` and `avm2_turned_vary_high`: clean.

## Expected-flip ledger

| Row | Trace | Picture |
|---|---|---|
| `regression/avm2_turned_more_high` | new row, pass | new, pass (359 of 360, 0 of 0) |
| `regression/avm2_turned_more_low` | new row, pass | new, pass (163 of 165, 142 of 145) |
| `regression/avm2_turned_vary_high` | new row, pass | new, pass (744 of 745, 54 of 55) |
| `regression/avm2_turned_vary_low` | new row, pass | new, pass (505 of 510, 154 of 155) |
| `regression/avm2_turned_layers_high` | no change | bytes move, stays pass |
| `regression/avm2_turned_layers_low` | stays pass, 3 lines instead of 10 | bytes move, stays pass |
| `regression/avm2_turned_text` | no change | bytes move (by at most 4), stays pass |

No other row should move on either axis, in either mode.

## Not finished

- **A filter on the mask of a turned object (vary 35).** Flash blurs the mask, so it is an alpha mask: a turned object counts as cached, and a filtered mask is cached. We cut it with the stencil. Completion: in `avm2_turned_layer`, when the mask is
  bitmap-cached, paint the mask into a second layer of the bitmap's size (`turned_layer_open` can give one), run its filters there and multiply. `avm2_render_alpha_masked` does this for the stage, but its layers have the stage's size.
  One capture cell; ask for `cacheAsBitmap` on the mask without a filter, and for a half transparent one, before writing it.
- **Edges of masks at HIGH** (about 40 px a cell, max 52): the general antialiasing of masks, the same for flat objects.
- **`draw()` with a filter on the turned child at LOW** (more 25, 37 px in one row). Not looked into.

## Not verified by a capture

- `draw()` of a turned object that is itself the source, with a matrix (ours: the matrix applies). A projection set on a turned object inside `draw()` still counts for its children only. A turned object inside a flat mask inside `draw()`.
- Hit tests on a turned object with a `scrollRect` (ours: the rect does not count, as in the picture).
- A projection set again after a frame was drawn (ours: the first eye again until the next frame).
- The browser build was not made here (no emsdk). The shader did not change.

## New unclaimed leads

- **The picture wrapper's traces of 3D objects in a constructor are not goldens.** Trace captures of 3D queries should be taken with `run_trace.py` (direct), and at each quality.

## LOCAL ORACLE REQUESTS

1. FLASH: `wave-4-prep/turned_more` and `turned_vary`, **trace, direct** (`run_trace.py`), at HIGH and at LOW. Compare the lines of cells 18 to 20 and 36 to 41 with ours. If they are normal there, the captured SWFs can replace the
   shortened ones, and the full traces can be the goldens. At LOW, compare the lines of cells 6 to 9 and 0 to 11 too: they are the ones with the eye in quarter pixels, and the wrapper is the only witness for them.
2. FLASH: `w1-3d-objects-oracle/turned_layers`, **trace, direct, at LOW**, to give `avm2_turned_layers_low` its lines back.
3. FLASH: the mask variants named under "Not finished".
