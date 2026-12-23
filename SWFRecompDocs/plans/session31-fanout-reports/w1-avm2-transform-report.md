# s31 w1-avm2-transform: display transforms in 16.16 fixed point (AVM1 + AVM2), `drawGraphicsData` bounds and styles

Wave 1 (implementation). Cloud worker, branch `fanout/w1-avm2-transform`, measured on `origin/master` `f5e4b8a4`, then merged with
`12953aa2` (the patch applies there). Upstream
Ruffle read at `3e5914c74`. Dawn, apt and Pillow all OK. Corpus downloaded: avm1, avm2, from_gnash, from_shumway, visual,
timeline, text, mixed_avm, fonts, swf. The two clean-vs-patch legs ran on the same box.

**New files**
- `SWFModernRuntime/include/fixed16_matrix.h` (header only, one helper for both VMs; no source-list change needed, the
  CMake, `verify_output.py` and wasm builds all take the whole include directory)
- `SWFRecompDocs/plans/session31-fanout-reports/w1-avm2-transform-report.md`, `w1-avm2-transform.patch`,
  `w1-avm2-transform-gate-rows.txt` (the 540 gated rows)
- `SWFRecompDocs/plans/session31-fanout-reports/w1-avm2-transform-oracle/` (two AS3 probes + `build_swf.sh`; not run)

**Edited, not in the patch:** `ruffle-tests/tests/swfs/from_gnash/misc-swfc.all/ignored_tests.txt` (entry pruned),
`ruffle-tests/policy/GNASH_ACCEPTED_DIFFS.md` (entry resolved), `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (2
entries at EOF). They are in the branch commit.

## Verdicts

**GO, landed. +5 pass, +2 `ruffle_matched`, 0 trace losses** on a 552-row trace gate and 0 image-status moves on 305
rendered rows. One already-failing image (`acid-image`) moves 27 pixels, most of them away from its golden.

| item | result |
|---|---|
| scale setters, rotation setter, float32 inverse (AVM2) | **GO**: 3 rows mismatch → pass, byte-exact |
| the same in AVM1, one shared helper | **GO**: `rotation_table` → pass. The s29 rounding hack in `transformMatrixGetter` is gone, the helper replaces it |
| gnash `matrix_accuracy_test1` (a `NO_GO_REGISTER` row) | **GO, a bonus flip**: mismatch → pass, 18/18, byte-identical to the Flash 10 capture |
| `displayobject_rotation_nan_mirrored` | **PARTIAL**: → `ruffle_matched`. One line differs from Flash and its rule is not known |
| `graphics_draw_graphics_data` | **PARTIAL**: → `ruffle_matched`, 6 of 333 lines left (217 before). One rule not known |
| `displayobject_rotation_z` | kept (`ruffle_matched` in both legs; it is not a pass today) |
| `set_property_values`, gnash `matrix_test` | no output change: they do not depend on this (see below) |

## EXPECTED-FLIP LEDGER

Trace, graphics and no-graphics alike:

| row | before | after | lines wrong before → after |
|---|---|---|---|
| `avm2/displayobject_scale_fixed_point` | mismatch | **pass** | 60 → 0 of 79 |
| `avm2/displayobject_rotation_fixed_point` | mismatch | **pass** | 82 → 0 of 110 |
| `avm2/displayobject_globaltolocal` | mismatch | **pass** | 28 → 0 of 45 |
| `avm1/rotation_table` | mismatch | **pass** | 32 → 0 of 36 |
| `from_gnash/misc-swfc.all/matrix_accuracy_test1` | mismatch (ignored) | **pass** (no longer ignored) | 3 → 0 of 18 |
| `avm2/displayobject_rotation_nan_mirrored` | mismatch | **ruffle_matched** | 1 → 1 of 5 |
| `avm2/graphics_draw_graphics_data` | mismatch | **ruffle_matched** | 217 → 6 of 333 |

`matrix_accuracy_test1__fp9` is `ruffle_matched` after; because it was filtered through the bare entry, un-ignoring adds
that row to the filtered results too.

Status unchanged, trace output moved (all nearer the golden except `displayobject_rotation_z`, whose lines were already
wrong):

| row | status | what moved |
|---|---|---|
| `visual/avm2_fill_u32max` | mismatch both | 6 of the 12 wrong lines fixed (`GraphicsSolidFill(0xFFFFFFFF)` is no fill; drawn strokes are hit). The 6 left are `beginFill(0xFFFFFFFF)`, w1-bitmap-filters' item: **the row should pass once both patches are in** |
| `avm1/globals_monkeypatch` | mismatch both | `clip.transform` of a freshly attached clip was `undefined`, now a `Transform` |
| `avm1/local_to_global` | pass both | `190.15` → `190.2`, now byte-exact |
| `avm1/stage_object_properties`, `_swf6` | pass both | `_width`/`_height` one twip nearer (lines not byte-exact 9 → 6, 10 → 7) |
| `avm2/displayobject_width`, `_height` | pass both | read-backs nearer (lines not byte-exact 226 → 30, 119 → 55; the rest differ in the last double digit) |
| `avm2/displayobject_rotation_z` | rm both | the 2D matrix it prints is now 16.16; Flash prints `null` there |

Pixels: no image status moves. Two rows move, both fail before and after:

| row | moved | against its golden |
|---|---|---|
| `visual/avm2_fill_u32max` | 25 pixels | **nearer**: outliers 150 → 100 channels; the rest is `beginFill`, as above |
| `from_shumway/acid/acid-image` | 27 pixels of 262144 (81 channels, max 38) | **farther**: outliers over the row's tolerance 733 → 766 (limit 9). 14 channels nearer, 67 farther |

`acid-image` runs `rotation++` every frame on a photo. The matrix values are the ones the FP32 goldens above give, so the
stored matrix is right; the moved pixels are single texel-edge ties in how the rotated bitmap is sampled. I did not find
which sampling rule Flash uses. The row was 700 outliers over its limit before.

## The rules landed

Helper: `SWFModernRuntime/include/fixed16_matrix.h`.
1. **Setters** (`fixed16_matrix_rebuild`): a scale or rotation write rebuilds a, b, c and d from scale, rotation and skew.
   Inputs truncate to 16.16, out of range becomes the most negative value, the sine comes from a quarter-degree table,
   products round. The getter returns the value that was set; setting the value it already has changes nothing.
   AVM2: `avm2_display.c` `set_transform_component`. AVM1: `action.c` `mcSetScaleRotation`, used by every write path
   (SetMember, SetProperty, SetVariable, `_width`/`_height`).
2. **Rotation is stored as given** and normalised by the getter, so 360 after 0 rebuilds.
3. **Inverse** (`transform_invert`): float32, no determinant cutoff; a pure scale inverts per axis. Refused → the point
   comes back unchanged and `hitTestPoint` is false (`point_in_self`, `pk_in_scroll_rect`, the button hit path).
4. **AVM1** keeps the exact matrix beside the scale/rotation fields (`exact_m_*`, `mc_exact_matrix_live`), and all
   readers, the renderer included (`tag.c` `apply_as_transform`), use it. One function, `mcFieldsMatrix`, replaces six
   copies of the cos/sin code. Scale, rotation and skew are doubles.
5. **Device text turned by exactly 90°** (`avm2_text.c` `et_device_font_scale_x`): a and d are now exactly 0, so the
   y-to-x ratio is read from b and c. It used to come out of cos(90°) rounding noise. Without this,
   `visual/edittext/edittext_device_transform_negative` moves 6 lines away from Ruffle; the gate caught it.
6. **`drawGraphicsData`** (`avm2_display.c`). `gfx_decode_path` never added its points to the drawing's bounds, so
   `drawPath` shapes also had a 0×0 box. Also from the golden: triangles count towards the bounds without a fill and take
   the current stroke; a null stroke fill clears the line; a fill that is not a paint keeps the previous line; colour
   0xFFFFFFFF is no fill; null bitmap/colors/shader throws #2007 with Flash's inner frames; gradient arrays coerce stop
   by stop; a drawing with no fill and no line is not hit (`has_pick_geometry`); a stroke's bounds use its whole-pixel
   width, half to even.

Two parts of 6 go past what the golden shows. A stroke with a null-`colors` gradient throws from `lineGradientStyle()`
by analogy with `lineBitmapStyle()`. The whole-pixel stroke bounds also apply to `lineStyle` (the golden has only
0.5 on a `GraphicsStroke`; the whole-pixel declaration itself is from the s28 stroke-snap captures).

## Gates

**Trace.** 540 rows (`w1-avm2-transform-gate-rows.txt`): every downloaded row whose SWF names a transform property, or whose
golden mentions a matrix, scale, rotation, width, height or bounds, minus the stage3d, matrix3d, pixelbender, away3d and
non-draw bitmapdata families. Per suite: avm1 118, avm2 206, from_gnash 76, from_shumway 30, visual 47, regression 49,
fonts 7, text 7. Actual output compared, clean master vs patch, no-graphics, `-O0`:
- 526 byte-identical with the same status; 14 moved. 13 are in the ledger, the 14th was
  `edittext_device_transform_negative` (rule 5), now fixed and byte-identical again.
- That sweep ran before the `drawGraphicsData` work and rule 5. The 73 rows that use the drawing API or hit testing (12 of
  them new to the gate) were run again on the final tree: 70 identical, the other 3 are `displayobject_globaltolocal`,
  `graphics_draw_graphics_data` and `avm2_fill_u32max`.
- Headline rows in graphics mode on the final tree: the statuses in the ledger. `regression/avm1_rotation_matrix_fixed`
  (the s29 fixture) passes.
- After merging `12953aa2` (which changes `action.c` a lot): all 220 avm1, gnash and avm1-regression rows of the gate (all
  but `matrix_test`, run on its own before the merge), new master vs the merged tree. 214 identical, the same 6 ledger
  rows moved, no losses. The headline rows in graphics mode give the ledger's statuses. The AVM2 rows outside the headline
  and the render canary were not repeated after the merge.
- Not run: `from_avmplus`, `audio`, `import_assets`, `stage3d` (not downloaded) and the excluded families above. No
  Emscripten build was run.

**Render canary**, final tree against clean master, `-O0` both legs: 205 tests, **270/270 images md5-identical**, no trace
or image status moves. The standing set could not see this change, so I also rendered the 100 other image rows that name
a transform property: 165 identical, 8 that render nothing in either leg, and the 2 above. Three members appended to
`render_canary_tests.txt`: `visual/avm2_fill_u32max`, `visual/scale_rotation_cache`, `from_shumway/acid/acid-image`.
The canary overlapped rule 5's edit by a few tests at its start.

No new `regression/` fixture: each landed rule has an FP32 golden in the corpus.

## Refuted or not landed

- **`set_property_values`**: swf5/6/7 already pass; swf4 stays a mismatch with identical output. Its remaining lines are
  `Object is not a function` warnings and SWF4 number conversion, not transforms. The register row stands.
- **gnash `matrix_test`**: passes on clean master and after, output byte-identical.
- **`rotation = NaN`**: Flash leaves (−1,0,0,1) alone but rebuilds (−2,0,0,3). Several rules fit three points, so none
  was landed.
- **Thick strokes**: a 255 px stroke round a 40 px square is not hit at the centre in Flash. Even-odd overlap and an
  inside-out inner outline both fit. Landing either would make small dots drawn with thick strokes unclickable if it is
  wrong, so it waits for the capture.

## Unfinished, with completion

| row | what is left | completes with |
|---|---|---|
| `displayobject_rotation_nan_mirrored` (rm → pass) | 1 line | `rotation_nan_probe`, then a condition in `set_rotation_internal` |
| `graphics_draw_graphics_data` (rm → pass) | 6 lines, one rule | `thick_stroke_hit_probe`, then a stroke rule in `shape_contains_local` |

## For the coordinator

- `NO_GO_REGISTER.md` row for `matrix_accuracy_test1` and its mentions in `PROJECT_STATE.md` line 83 and
  `variant-grading.md` are now out of date (not edited here).
- Overlap: w1-avm2-lifecycle also edits `avm2_display.c` (goto/loader/frame code; I did not touch it), and
  w1-bitmap-filters edits `gfx_begin_fill` (untouched; my 0xFFFFFFFF rule is in `gfx_apply_fill_carrier`).

## New unclaimed leads

- `avm1/stage_object_properties` (passing within tolerance): `_width` reads 200 where the golden has 199.95, and 25 where
  it has 24.9946. Same rows before and after.
- `avm2/displayobject_rotation_z`: Flash returns `transform.matrix == null` once `rotationZ` is set, and `rotationZ` reads
  0 after `rotation` is set. Both VMs' 2D code is now right; what is left is the 3D side.

## LOCAL ORACLE REQUESTS

Build with `w1-avm2-transform-oracle/build_swf.sh` (needs mxmlc; there is no AS3 compiler in the cloud, so **these sources
have not been compiled**). FLASH, trace only, Flash Player 32, default options.

1. **FLASH** `rotation_nan_probe/test.swf`: what `rotation = NaN`, 0 and 360 do to 19 matrices, with and without
   reading the properties first. Decides the last line of `displayobject_rotation_nan_mirrored`.
2. **FLASH** `thick_stroke_hit_probe/test.swf`: a row of hit tests through five outlines at ten stroke widths. Decides the
   last 6 lines of `graphics_draw_graphics_data`.
