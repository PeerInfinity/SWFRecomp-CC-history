# w1-curve-steps: how Flash steps a curve, roots up to version 12

**Status: final.**

## Verdicts

1. **GO: the rule is found, and it is exact.** Flash's steps are plain forward differences in fixed point, and only their precision was wrong in our code. `avm1_mask_edges_high`: 120 px off to **0**. The 240 curves of `curves_avm1` at HIGH: 1,341 px to **0**.
2. **No picture gets worse.** 264 rows, 360 pictures: 13 move and all 13 get closer to their golden. No trace and no verdict changes.
3. **Held out, and exact too:** the 240 curves at LOW, `avm1_mask_edges_high`, `avm1_morph_masks_high`, `swf_9_masks`, `swf_10_masks`, and Flash's root pictures of three stroke fixtures.
4. **Roots from version 13 on were right already:** 0 px off in `one_v13` and `circles_v13`. That code is not touched.
5. **`definefont4` does not gain.** Its root is version 15, so its curves take the float path. It stays at 21 channels (7 px).
6. **Four goldens are replaced** by Flash's picture of the movie as the root, and leave `wrapper_goldens.txt`. Three of the four are exact now.

## New files

- `ruffle-tests/tests/swfs/regression/_lib/curve_steps.py`
- `ruffle-tests/tests/swfs/regression/{avm1_curve_steps_v08_high,avm1_curve_steps_v13_high,avm1_circle_steps_v08_high,avm1_many_curves_high,avm1_many_curves_low}/`: `create_test_swf.py`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png` each
- Not in the patch: `SWFRecompDocs/plans/session34-fanout-reports/w1-curve-steps/model.py`, the offline model and its check against ten captures

**Changed:** `render_webgpu.c` (`lqs_bent_fixed` only); `render_canary_tests.txt`; the regression `README.md`; `wrapper_goldens.txt`; the `test.toml` of 12 fixtures; `output.expected.png` of four.
**The patch holds all of these**, so it is wider than the standard file list, and it is a `--binary` patch.

**Base:** `origin/master` at `0a73f053`. **Upstream Ruffle:** `406411b2570d542934b45c2adad69d8db9bf4a5f`. **CI:** graphics, `categories=all`; no recompiler or AVM2 emission change.

## The rule

For a curve that only goes down, `h` rows high, relative to its top end `p0`, with control point `c` and end `e`:

```
n    = 2 h
dt   = 1 / n        cut to 2^-24
dt2  = dt x dt      rounded to 2^-24
step = 2 (c - p0) dt                    (8.24)
then, until y reaches the row:
    point += step, cut DOWN to 2^-16    (16.16)
    step  += 2 (p0 - 2 c + e) dt2
```

What was wrong before: our speeds were cut at 2^-16 and `dt` was kept at 2^-30.

The brief's structure questions, each answered from the pictures:

| Question | Answer |
|---|---|
| Does the error depend on where the curve lies? | **No**, for version 8. All 16 curves give the same picture at every offset. That is what made it possible to read the edge on every quarter row |
| Does it grow along the curve? | Only a little, through `dt2`. Most wrong rows are **exact landings**: where the curve would meet a row exactly, the cuts decide whether it falls just short and takes one more step |
| Is there a split in x, or where the curve turns back in x? | **No.** Curves 4 to 7, 9 and 15 of the probe turn back in x and are stepped whole |
| Is the step seeded again every few rows? | **No** |
| Is there a flatness test that sets the number of segments? | **No**, it is always two steps per row. The known halving above 256 units stays as it was |
| Does the direction of travel matter? | **No**, a curve is always stepped from its top end |

A step count that is a power of two shows the landings best: at `h` = 64, `1 / 128` is exact, the curve lands on the row, and there is no extra step. At `h` = 60 there is one.

**What fitted it:** `one_v8` (16 curves) gave most of the form, `circles_v8` the precision of the points, and `curves_avm1` at HIGH the precision of `dt` and the test `y < row`. So the circles are **not** held out, although the brief asked for that: without them the first form was exact on `one_v8` and still 120 px off on the circles. The held-out pictures are those of verdict 3.

`model.py`, wrong px:

| Capture | Before | After |
|---|---:|---:|
| `one_v8`, HIGH | 320 | 0 |
| `circles_v8`, HIGH | 240 | 0 |
| `curves_avm1`, HIGH | 1,341 | 0 |
| `curves_avm1`, LOW | 11 | 0 |
| `strips_avm1_h150`, `h200`, `h250`, `h400`, LOW | 3, 3, 4, 4 | 0, 0, 0, 0 |
| `strips_avm1_h300`, LOW | 5 | 1 (lead 1) |

## Before and after

Clean `origin/master` against the patch, same box, `--mode=graphics`. Channels off the golden / off by more than 2 / largest difference. The first 13 rows are every picture of the sweep that moved.

| Row | Before | After |
|---|---:|---:|
| `regression/avm1_mask_edges_high` | 314 / 269 / 16 | **0 / 0 / 0** |
| `regression/avm1_morph_masks_high` | 60 / 58 / 41 | **0 / 0 / 0** |
| `visual/cache_as_bitmap/oversize/swf_9_masks` | 4 / 4 / 16 | **0 / 0 / 0** |
| `visual/cache_as_bitmap/oversize/swf_10_masks` | 4 / 4 / 16 | **0 / 0 / 0** |
| `regression/avm1_child_shapes_high` | 38 / 30 / 16 | 8 / 0 / 1 |
| `regression/text_curved_mask_high` | 111 / 111 / 14 | 9 / 9 / 12 |
| `regression/avm1_morph_shapes_high` | 324 / 304 / 214 | 111 / 111 / 214 |
| `regression/avm1_morph_bitmap_stroke_high` | 291 / 271 / 32 | 177 / 167 / 32 |
| `regression/avm1_text_mask` | 250 / 250 / 64 | 212 / 212 / 64 |
| `regression/avm1_advanced_text` | 3,834 / 699 / 68 | 3,810 / 675 / 68 |
| `regression/avm1_morph_masks_low` | 6 / 6 / 223 | 3 / 3 / 223 |
| `regression/avm1_morph_shapes_low` | 6,562 / 45 / 255 | 6,556 / 39 / 255 |
| `from_shumway/3_joystick` | 66,200 / 1,473 / 52 | 66,080 / 1,403 / 52 |
| `regression/avm1_curve_steps_v08_high` (new) | 960 / 960 / 16 | **0 / 0 / 0** |
| `regression/avm1_circle_steps_v08_high` (new) | 720 / 720 / 16 | **0 / 0 / 0** |
| `regression/avm1_many_curves_high` (new) | 4,023 / 4,023 / 64 | **0 / 0 / 0** |
| `regression/avm1_many_curves_low` (new) | 33 / 33 / 255 | **0 / 0 / 0** |
| `regression/avm1_curve_steps_v13_high` (new) | 0 / 0 / 0 | 0 / 0 / 0 |

**The rows that leave `wrapper_goldens.txt`,** both sides drawn as version 8 against `pre-launch-oracles/root_goldens/<row>.root.png`:

| Row | Before | After |
|---|---:|---:|
| `avm1_stroke_turned_curves` | 420 / 420 / 32 | **0 / 0 / 0** |
| `avm1_thick_stroke` | 250 / 250 / 64 | **0 / 0 / 0** |
| `avm1_stroke_pixel_snap_matrix` | 48 / 48 / 16 | **0 / 0 / 0** |
| `scene_edges_high` | 2,263 / 500 / 15 | 1,730 / 44 / 15 |

Two rows stay on the list. The patch does not change them as roots:

- `avm1_scrollrect_text_high`: 6,478 channels off its root picture
- `lowq_sample_point_probe`: 2,192, because its root picture has no bitmap fills

## Checks

- **Which rows ran:** every picture row of a movie below version 13 in the 11 suites I downloaded plus `regression/`, without the wrapper rows, and every AVM1 row that uses `BitmapData.draw`: 264 rows, 179 of them in `regression/`. All 264 traces pass on both sides.
- **Suites:** `avm1`, `avm2`, `from_gnash`, `from_shumway`, `visual`, `text`, `timeline`, `fonts`, `swf`, `import_assets`, `audio`, `mixed_avm`. `stage3d` and `from_avmplus` were not downloaded.
- **Final run:** 36 rows on the delivered code, both sides; only a comment and README wording changed after it, and the patched side was run once more with the same 36 pictures. All 36 pass with the patch. On clean master the four new version 8 fixtures fail, as they should.
- **Version 13 and later:** ten such rows, `acid-shapes` and `strokes/scale` among them, are byte-equal.
- **Canary:** I did not run the whole list. The rows left out are of version 13 and later, which do not reach the changed function.
- **no-graphics:** two rows pass. The change is in the renderer only.
- **Not measured:** speed. The loop does the same number of steps, with whole-number additions instead of a multiplication and a rounding each.
- **Not built:** a browser build, as there is no `emcc` here. The changed function has no `#ifdef` and no new symbol.

## EXPECTED-FLIP LEDGER

| Axis | Row | Expected |
|---|---|---|
| trace | any existing row | no change |
| trace | the five new fixtures | pass |
| pixels | the five new fixtures | pass, exact |
| pixels, fail to pass | none on the board: the rows that become exact passed within their limits | |
| pixels, pass to fail | none | |
| pixels, same verdict but closer | the 13 rows and the four root rows above | the numbers above |

**Limits lowered to what is left** (if one of these goes red by a few channels, look for a sibling's change first):

| Row | Limit before | Now |
|---|---|---|
| `avm1_mask_edges_high` | 1,133 at tolerance 3 | 0 at 0 |
| `avm1_morph_masks_high` | 58 at 2 | 0 at 0 |
| `avm1_stroke_turned_curves` | 9 at 2 | 0 at 0 |
| `avm1_stroke_pixel_snap_matrix` | 30 at 2 | 0 at 0 |
| `avm1_thick_stroke` | 0 at 16 | 0 at 0 |
| `avm1_child_shapes_high` | 30 at 2 | 0 at 2 |
| `scene_edges_high` | 50 at 2 | 44 at 2 |
| `text_curved_mask_high` | 111 at 1 | 9 at 1 |
| `avm1_morph_shapes_high` | 324 at 0 | 111 at 0 |
| `avm1_morph_shapes_low` | 45 at 2 | 39 at 2 |
| `avm1_morph_masks_low` | 6 at 2 | 3 at 2 |
| `avm1_morph_bitmap_stroke_high` | 291 at 0 | 177 at 0 |

I left the limits of `avm1_advanced_text` and `avm1_text_mask` alone, because the text slots of this wave work on those rows.

## For the coordinator

- **Take the fixtures and the four goldens from the branch, or apply the patch with `git apply --binary`.**
- **Register §1b,** "Curve steps of circles at HIGH, roots up to version 12": closed by this patch.
- **Playbook:** "up to 12 in 16.16 fixed point" can now say how: points 16.16, steps 8.24, each step cut down.

## Not finished

Nothing of the brief is open. The one LOW pixel is lead 1.

## New unclaimed leads

1. **The first row of a strip at LOW, version 8:** one px of `strips_avm1_h300` (curve 69 of the scene, row 162) is an exact tie. Rounding the slope of that one chord to nearest, instead of cutting it, gives 0 px in all six LOW captures. One pixel is not enough to change a rule. *Completion mechanism:* a LOW capture of `curves_avm1`-like scenes at several more stage heights, with many ties on strip rows.
2. **What is left in `avm1_morph_shapes_high` (37 px) and `avm1_morph_bitmap_stroke_high` (59 px)** did not move with the curves. Their notes name strokes and a mitre.
3. **`avm1_child_shapes_low`** keeps 48 channels, unchanged by the new steps. `w5-version-edges` suspected the window pin; its request 3 asks for the picture without it.

## LOCAL ORACLE REQUESTS

None needed for this patch. Lead 1 would need: FLASH, image, LOW, `direct_shot.py`, scenes of `gen_curves.py` at stage heights 320 to 560 in steps of 16.
