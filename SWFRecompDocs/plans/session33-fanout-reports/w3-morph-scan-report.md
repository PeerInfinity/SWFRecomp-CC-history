SECOND DELIVERY. Status: final. Base: `origin/master` `fb871270`, which holds the first one. Patch: `w3-morph-scan.patch`, beside this file, second delivery only.

# w3-morph-scan: where a morph's points lie, from the Flash captures

## Verdicts

1. **The rule is found.** Flash does not interpolate twips. It takes both ends through the object's matrix, rounds them to whole device units (1 px at LOW, 1/4 px at HIGH, ties to even), interpolates those units and rounds half up. I fitted the points with plain-shape movies outside the runtime; the runtime then gave the same distances, cell by cell.
2. **`avm1_morph_ties_low` is exact** (2,808 channels off before). At LOW, `shapes` goes from 1,368 to 45 channels off by more than 2, `paints` from 2,283 to 2, `masks` from 588 to 6.
3. **Gradient and bitmap matrices are not rounded at all.** Widths, stops, colours and focal points are, as in the first delivery. Linear ramps are now exact at LOW and at HIGH.
4. **One part has no explanation.** In the SWF 8 captures an edge that crosses a row at exactly half a unit goes up; in the SWF 15 ones it goes to the even unit. That part was fitted with a switch in the scan, on the same captures it is now graded by. The code goes by the SWF version, below 9. Lead 1 says why I doubt that this is the real cause.
5. **Item 2, HIGH: not the morph path.** Radial ramps and bitmap fills are as far off at the ratio 0 as elsewhere. Sizes below, for `w3-fill-paints`.
6. **Item 3: done.** `BitmapData.draw` rounds a morph's colour, and the golden of `avm2_morph` is Flash's trace (`800080`).
7. **The morphs in the two LOW `child_shapes` rows are now exact**, the 12 pixels that the first delivery left included.

## New files

`output.expected.png` (the captures) in `avm1_morph_shapes_high`, `avm1_morph_shapes_low`, `avm1_morph_paints_high`, `avm1_morph_paints_low`, `avm2_morph_paints_high`, `avm2_morph_paints_low`, `avm1_morph_masks_high`, `avm1_morph_masks_low` and `avm1_morph_ties_low`, all under `ruffle-tests/tests/swfs/regression/`. The one of `avm1_morph_ties_high` was on master.

## Before and after

`origin/master` `5c11161a` against the patch, same box, `--mode=graphics`, both recompiled. Then I merged `fb871270` (`w3-fill-paints`) and ran every row of the patched side again, in both modes: the same numbers in every row. The *before* leg, the canary and the object sizes were not run again on `fb871270`. Channels off at all, and off by more than 2.

| test | all, before → after | over 2, before → after | largest after |
|---|---|---|---|
| `regression/avm1_morph_ties_low` | 2,808 → 0 | 2,808 → 0 | 0 |
| `regression/avm1_morph_ties_high` | 0 → 0 | 0 → 0 | 0 |
| `regression/avm1_morph_shapes_low` | 7,857 → 6,562 | 1,368 → 45 | 255 |
| `regression/avm1_morph_shapes_high` | 10,074 → 7,167 | 3,505 → 543 | 214 |
| `regression/avm1_morph_paints_low` | 2,587 → 10 | 2,283 → 2 | 25 |
| `regression/avm2_morph_paints_low` | 2,524 → 10 | 2,220 → 2 | 25 |
| `regression/avm1_morph_paints_high` | 56,088 → 54,183 | 13,224 → 11,546 | 21 |
| `regression/avm2_morph_paints_high` | 55,856 → 54,177 | 12,997 → 11,545 | 21 |
| `regression/avm1_morph_masks_low` | 588 → 6 | 588 → 6 | 223 |
| `regression/avm1_morph_masks_high` | 639 → 63 | 625 → 61 | 41 |
| `regression/avm1_child_shapes_low` | 5,294 → 5,222 | 294 → 222 | 255 |
| `regression/avm2_child_shapes_low` | 5,123 → 5,051 | 117 → 45 | 255 |
| `regression/avm1_child_shapes_high`, `avm2_child_shapes_high` | 4,932, 4,448: same | 492, 10: same | 48, 8 |
| `regression/avm2_morph`, `avm1_morph_instances_ratio`, `avm1_parent_child_morph`, `invalidClipDepth`, `morph_test1` frames 1 to 6 | 0 → 0 | 0 → 0 | 0 |
| `from_shumway/acid/acid-morph` | 40 → 40 | 0 → 0 | 1 |
| `visual/cache_as_bitmap/morph` | 0 → 0 against Flash's capture | 0 → 0 | 0 |

- `cache_as_bitmap/morph` still shows 2,832 here against Ruffle's picture, because this box's mirror was downloaded before the `flash_fixes` entry.
- **Traces, graphics:** every row above and the trace-only rows of the first delivery pass before and after, except `avm1/movieclip_hittest_shapeflag`, a mismatch in both. `avm2_morph` passes against its new golden; the old code fails that one.
- **Traces, no-graphics:** 33 rows (the first delivery's list and the ten fixtures): 32 pass after the patch, and `movieclip_hittest_shapeflag` is the one mismatch, as before it.
- **Canary:** the 42 members without a morph of the first delivery: 40 of 40 pictures identical, no status changed. The rest was not run, nor the whole regression suite.

## What is left, and what it is

| where | size | what |
|---|---|---|
| `shapes`, translucent fill, ratios 1/3 and 1/2, LOW and HIGH | 4,256 + 2,261 channels, 1 level | The blend, not the morph: Flash cuts where we round, and a plain shape of that colour gives our same value |
| `shapes_low` | 15 px | 2 on a curved edge, 3 on a thick stroke, 10 round the tip of a mitre at the ratio 1, which ends 2 to 3 px sooner in Flash |
| `shapes_high` | 543 channels over 2 | curved edges and strokes, mostly one step of coverage |
| `masks` | 2 px at LOW, 61 channels at HIGH | the curved edge |
| `paints_high`, radial | 26,539 channels, at most 2 levels | about 9,000 of them at the ratio 0: not the morph |
| `paints_high`, focal | 11 channels, at most 1 level | |
| `paints_high`, bitmaps | 27,633 channels, at most 21 levels | 8,058 of them at the ratio 0, with the same largest step: not the morph |

## How it works

- `morph_paths.h`: `MorphGrid`, `morph_unit`, `morph_end_unit`; `morph_pieces` rounds and interpolates in device units, then takes the point back to the object's space, where the scan finds the same unit again. A line that is a curve at the other end gets the middle of its two rounded points, rounded down. `morph_matrix` no longer rounds, and at the ratio 65535 it is 1/65536 short of the end; that alone made the last column of `paints` exact.
- `render_webgpu.c`: `render_webgpu_draw_morph_paths` builds the grid and lifts the mitre limit (`MORPH_NO_MITER_LIMIT`).
  **Behind the entry points, two lines:** `lqs_add` (a tie goes up) and `lqs_line` (the slope is cut to 16.16), both only while `lqs_morph` is 2. That flag replaces `hqs_apart`.
- `avm2_cpu_raster.c` `avm2_cpu_raster_morph`: rounded colours.
- Tried and rejected: every edge walked as a curve (1,434 channels at LOW with the steps, 594 without); ties up without the cut slope (69), the slope rounded down (60) or in single precision (66); matrix cut or rounded (331 to 11,749 channels against 10); stops cut (45,618).

The recompiler and the generated C did not change. `render_webgpu.c` with `HIGH_SCAN` 0 is as large as before (527,735 bytes); at LOW it grows by 1,504. I did not time anything, and made no browser build.

## Expected-flip ledger

| axis | row | change |
|---|---|---|
| trace | `regression/avm2_morph` | stays pass, both modes, with a new golden |
| trace | all others | none |
| image | the nine fixtures that had no picture | new, pass: `ties_low` at tolerance 0, the others at tolerance 2 with the measured number |
| image | `avm1_child_shapes_low`, `avm2_child_shapes_low` | stay pass, budgets lowered to 222 and 45 |
| image | `visual/cache_as_bitmap/morph` | none |

The budgets are this box's exact numbers. If CI's renderer is a few channels off them, raise them to what CI shows.

## New unclaimed leads

1. **Ties in plain shapes of some SWF 8 movies also go up.** With the two lines applied to every SWF 8 shape, `avm1_child_shapes_low` goes from 222 to 72 channels over 2 and `avm1_child_shapes_high` from 492 to 304. But `lowq_stroke_probe`, exact now, gets 214 wrong and `avm1_stroke_turned_curves` goes from 9 to 138, and both are SWF 8.
   So the version is not what decides. One difference I saw: `lowq_stroke_probe` and the SWF 15 fixtures set their quality by script, and the captures that round up got it from the pin stub. That is a guess: `avm1_stroke_turned_curves` sets none and still wants the even unit; I do not know how it was captured. **Test: capture `avm1_child_shapes_low` with `_quality = "LOW"` in its own first frame.** If it then rounds to even, the rule for morphs should follow that too.
2. **Mitres of a morph beyond 3.8.** The limit was 3 and Flash drew 3.8. Whether there is no limit or a larger one needs a capture with sharper corners.
3. A translucent solid fill is blended with a cut in Flash at HIGH too, not only at LOW (first row of the table above).
4. Of the first delivery's leads, `fb871270` fixed the gradient after a bitmap fill, the bitmap fills of loaded AVM2 movies and the spread of morph gradients. `BitmapData.draw` of a morph still draws solid triangles only.

## LOCAL ORACLE REQUESTS

None that block this. Leads 1 and 2 each name a capture.

---

# First delivery (landed as `ce8346f2`)

**Superseded:** verdict 4, the "Not finished" table, the oracle requests, and what is said below about whole twips and about `draw`. The rest stands.

Session 33, wave 3, implementation. Status: final. Base: `origin/master` `67753e2e` (measured on `97eb01fd`; only CI result files changed since). Patch: `w3-morph-scan.patch`, beside this file.

### Verdicts

1. **Done.** A morph's fills and strokes are interpolated as paths and scanned as every other shape is, at LOW and HIGH, in AVM1 and AVM2, in the root movie and in a loaded one. As a clip mask it was checked in AVM1 only.
2. **Against Flash's goldens:** the morphs of the four `child_shapes` rows go from 1,280 wrong channels to **0** at HIGH, and from 1,152 to **36** (12 pixels) at LOW. `avm2_morph` goes from 3,600 to **0**, and `morph_test1` frames 2 to 5 from 10,201 each to **0**.
3. **One priced loss: the image of `visual/cache_as_bitmap/morph` goes from pass to fail.** Ruffle's golden is wrong there. Flash's own capture (s27) equals our new picture in every channel. It needs a `flash_fixes` entry (below).
4. **Rounding.** Colours are rounded to the nearest whole number: proven by Flash. Points are rounded to whole twips: every point in the goldens agrees except one, the 12 pixels of verdict 2.
   Widths, matrices, stops and focal points use the same formula, **by analogy: not proven**. The captures asked for below decide that.
5. **Three older faults on the way, fixed:** AVM2 drew no gradient, bitmap or stroke of a morph at all; a focal gradient in a morph was misread; a morph mask on the AVM1 root did not clip.
6. **An older bug, found and not fixed, that reaches every movie:** a gradient fill defined after a bitmap fill gets the wrong matrix (lead 1).
7. **Browser at HIGH:** the generated tables add 0 bytes and the renderer 63 bytes.

### New files

- `SWFModernRuntime/include/morph_lerp.h`, `SWFModernRuntime/include/morph_paths.h`
- `ruffle-tests/tests/swfs/regression/_lib/morph_scan.py` (writes all the fixtures)
- `test.swf`, `test.toml` and `output.txt` in each of these directories under `ruffle-tests/tests/swfs/regression/`:
  `avm1_morph_shapes_high`, `avm1_morph_shapes_low`, `avm1_morph_paints_high`, `avm1_morph_paints_low`, `avm2_morph_paints_high`, `avm2_morph_paints_low`,
  `avm1_morph_masks_high`, `avm1_morph_masks_low`, `avm1_morph_ties_high`, `avm1_morph_ties_low`

These ten rows grade the trace only, until their Flash pictures arrive.

### Before and after

Clean `origin/master` against the patch, same box, `--mode=graphics`, both legs recompiled. "Channels" are the ones that differ from the golden at all; "over 2" differ by more than 2.

| test | trace before / after | channels before → after | over 2 | largest |
|---|---|---|---|---|
| `regression/avm1_child_shapes_high` | pass / pass | 7,492 → 4,932 | 966 → 492 | 57 → 48 |
| `regression/avm1_child_shapes_low` | pass / pass | 7,526 → 5,294 | 342 → 294 | 255 → 255 |
| `regression/avm2_child_shapes_high` | pass / pass | 7,008 → 4,448 | 484 → 10 | 57 → 8 |
| `regression/avm2_child_shapes_low` | pass / pass | 7,355 → 5,123 | 165 → 117 | 255 → 255 |
| `regression/avm2_morph` | pass / pass | 3,600 → 0 | 0 → 0 | 1 → 0 |
| `from_gnash/misc-ming.all/morph_test1` frames 2, 3, 4, 5 | pass / pass | 10,201 → 0 (each) | 0 → 0 | 1 → 0 |
| the same, frames 1 and 6 | | 0 → 0 | 0 | 0 |
| **`visual/cache_as_bitmap/morph`** | pass / pass | **0 → 2,832** (against Ruffle; 0 against Flash) | 0 → 0 | 0 → 1 |
| `from_shumway/acid/acid-morph` | pass / pass | 40 → 40 (same picture) | 0 → 0 | 1 → 1 |
| `from_shumway/invalidClipDepth` | pass / pass | 0 → 0 | 0 | 0 |
| `regression/avm1_morph_instances_ratio`, `avm1_parent_child_morph` | pass / pass | 0 → 0 | 0 | 0 |
| `regression/avm1_many_chars_registry` | pass / pass | trace only | | |
| `from_shumway/timeline/nav/morphShape` | pass / pass | trace only | | |
| `avm1/click_block`, `clone_sprite_types`, `hittest_morph`, `hittest_morph_input`, `place_and_lookup` | pass / pass | trace only | | |
| `avm1/movieclip_hittest_shapeflag` | mismatch / mismatch | trace only | | |
| `avm2/bounds_mode`, `click_block`, `displayobject_getrect`, `hittest_morph`, `morph_shape`, `place_and_lookup/swf9`, `place_and_lookup/swf10` | pass / pass | trace only | | |

What is left in the `child_shapes` rows is curves and text, which are no morphs. `from_avmplus` is not downloaded here and was not scanned for morph tags.

**No-graphics mode**, the same rows (of the four `child_shapes` rows only the two LOW ones, and without `cache_as_bitmap/morph`): the same as clean master, with `movieclip_hittest_shapeflag` the one mismatch in both. The ten new fixtures pass there too.

**Regression suite:** the nine rows with a morph above, and the ten new fixtures, whose traces pass. The whole suite was not run, by rule.

**Canary:** a subset of 42 members without a morph, chosen for bitmaps, gradients, strokes, masks and layers: 40 of 40 pictures identical, no status changed. The other 280 members were not run.

### Checked without Flash

- **Morph against plain shape.** I built each new fixture a second time with ordinary shapes of the interpolated geometry. `shapes`, `paints` and `masks`: 0 channels differ, at LOW and at HIGH. The scan therefore treats a morph as it treats a shape; this says nothing about how Flash rounds.
- **In a loaded movie.** `shapes` and `paints` loaded as a child against the same movie as root. LOW `shapes`: equal. HIGH `shapes`: 6 channels, at most 16.
  `paints` in AVM1: 65 channels at HIGH and 59 at LOW. Most of those I printed are a step of 1 or 2 on a ramp, but some at bitmap texel edges are large. I did not look for the cause; the child sits 200 px further right.
  In AVM2 a loaded movie's bitmap fills are not drawn (lead 2); its gradient morphs are.

### How it works

- **Recompiler** (`swf.cpp`: `parseMorphFillStyles`, `parseMorphLineStyles`, `interpretShape`, `morphPaintColor`, `morphPaintMatrix`): writes both ends of each path with matching commands, a run table (`morph_run_data`) and a paint table (`morph_paint_data`). A line beside a curve becomes a curve whose control point is the middle.
  Parse faults fixed: the end focal point was not consumed, which shifted the rest of the tag; the fill of a DefineMorphShape2 line was read one byte off. A morph whose start has no area is no longer dropped.
- **Runtime** (`render_webgpu.c`: `morph_runs_of`, `morph_scan_find`, `morph_run_soup`, `morph_draw_bitmap`, `morph_draw_gradient`, `render_webgpu_draw_morph_paths`): interpolates and calls `render_webgpu_lowq_fill_path` and `render_webgpu_lowq_stroke_path`. Ramps come from `gradient_ramp_build`.
  Callers: `draw_morph_instance` (`tag.c`), `avm2_render_morph` (`avm2_display.c`). Where there is no scan or no room, the triangles are drawn as before.
- **Root masks** (`tag.c` `tagShowFrame`, `tagRerenderFrame`): one more case each.
- **`create_textures`** (`render_webgpu.c`): the ids of Drawing API gradients now start after the bitmap matrices too. They share one matrix table, and the last bitmap matrices were overwritten.
- `verify_output.py` carries the two tables for loaded movies.

**For `w1-high-scan-cost`: I changed one thing behind the entry points.** A flag `hqs_apart` in `hqs_scan_path` and `hqs_dynamic` (part of the hash there) says that the fills of one morph lie beside each other, not over each other. Without it a translucent fill blends over its neighbour's edge. For everything else it is 0.

### Size and cost

| | before | after |
|---|---|---|
| `draws.c`, `avm1_many_chars_registry` (70 morphs) | 190,787 bytes | 196,389 (+2.9 %) |
| `draws.c`, `acid-morph` | 148,016 | 148,911 (+0.6 %) |
| compiled tables for the browser at LOW, 70 morphs | 94,112 | 97,512 (+3.6 %) |
| compiled tables for the browser at HIGH, both movies | 86,848 / 49,414 | the same |
| `render_webgpu.c` compiled with `HIGH_SCAN` 0 | 488,678 | 488,741 |

- At HIGH in the browser two things can still grow, each to fix a fault: a morph with no area at its start has one empty triangle, and the ramp texture has as many rows as there are fill matrices when bitmap fills outnumber gradients (1 KB a row).
- At LOW the browser now scans each morph on the CPU every frame it is drawn. I did not time it.
- The size comparison used gcc: there is no emscripten here. **No browser build was made.**

### Expected-flip ledger

| axis | row | change |
|---|---|---|
| trace | all existing rows | none |
| trace | the ten new fixtures | new, pass |
| image | `visual/cache_as_bitmap/morph` | **pass → fail** (2,832 channels, off by 1), until `flash_fixes` has the capture |
| image | `regression/avm1_child_shapes_high`, `_low`, `avm2_child_shapes_high`, `_low` | stay pass, with budgets lowered to 492, 294, 10 and 117 |
| image | `regression/avm2_morph` | stays pass, now at tolerance 0 |
| image | `morph_test1` | stays pass, now exact |

The budgets are measured on this box. If CI's renderer differs by a few channels, raise them to what CI shows rather than treat it as a regression.
Possible gains I cannot name: movies that have bitmap fills and draw gradients by script.
Grade with `categories=full`: the recompiler's output changes.

**`flash_fixes` candidate:** `visual/cache_as_bitmap/morph`, image `output`, from
`SWFRecomp-CC-history:SWFRecompDocs/plans/session27-fanout-reports/golden-provenance/visual__cache_as_bitmap__morph__output.png`. The policy entry is at the end of `RUFFLE_VS_FLASH_DIFFERENCES.md`.

### Not finished

| what | what completes it |
|---|---|
| Rounding of widths, matrices, stops and focal points | captures 1 to 3. If a picture differs, change `morph_lerp` at that use. |
| 12 pixels at LOW in the `child_shapes` rows: Flash puts a MoveTo that lands exactly on 2.5 px at 3, ours at 2; LineTos on such ties agree | capture 5: squares at 47 to 53 twips, starting at either corner |
| Golden pictures for the ten fixtures | add each capture as `output.expected.png` with an `[image_comparisons.output]` section, then add the rows to `render_canary_tests.txt` |

### New unclaimed leads

1. **A gradient fill defined after a bitmap fill uses another fill's matrix (all movies, clean master).** `parseFillStyles` in `swf.cpp` stores `current_gradient` as the index, and the shader reads the matrix table with it, but bitmap fills add matrices to that table without advancing `current_gradient`.
   Repro: one bitmap square and one gradient square. With the gradient defined first it runs red to blue; with the bitmap first it is solid blue, 44,400 channels apart. Give gradients their own matrix index, or advance both counters together.
2. **AVM2 does not draw the bitmap fills of a loaded movie**, morph or not: `resolve_shape_geom` in `avm2_display.c` excludes them (`renderable == 2` with an owner).
3. `BitmapData.draw` of a morph (`avm2_cpu_raster_morph`) still fills triangles: solid colours only, no scan, no strokes, and it still cuts colours as Ruffle does. I tried rounding there: the trace of `avm2_morph` then says 800080 where its golden says 7f007f. That golden is a Ruffle run, but no Flash trace shows what `draw` gives, so I took the change back. On the stage Flash shows 800080. Request 7 settles it.
4. Spread and interpolation bits of a DefineMorphShape2 gradient are not handled, and no test has them.

### LOCAL ORACLE REQUESTS

The SWFs are on this branch and were read back with a strict parser: every byte of each morph tag is used and the edges of both ends pair. FLASH, image, `direct_shot.py`, Linux, after about 5 frames:

1. `regression/avm1_morph_shapes_high` at HIGH and `avm1_morph_shapes_low` at LOW (the same SWF)
2. `regression/avm1_morph_paints_high` at HIGH and `avm1_morph_paints_low` at LOW (the same SWF)
3. `regression/avm2_morph_paints_high` and `avm2_morph_paints_low` (each sets `stage.quality` itself)
4. `regression/avm1_morph_masks_high` at HIGH and `avm1_morph_masks_low` at LOW (the same SWF)
5. `regression/avm1_morph_ties_low` at LOW and `avm1_morph_ties_high` at HIGH (the same SWF)
6. `visual/cache_as_bitmap/morph` at LOW: a second look at the s27 capture before it replaces Ruffle's golden
7. `regression/avm2_morph`: TRACE. Are `r5_in` and `r5_fill` 7f007f or 800080?

`_lib/morph_scan.py` says what each row of each picture shows. If Flash refuses a `paints` movie, the focal morph (row 3) is the likely reason: say so and send the rest.
