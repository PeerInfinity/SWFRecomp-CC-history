# w1-pixel-tail: the other failing pictures, row by row

Session 33, wave 1, slot `w1-pixel-tail`. Diagnosis, plus one proved fix. Base: `origin/master` `2ebe3ad2`.
Upstream Ruffle: `8ac301c9348f11229d988b301eec4727d758e2fe`. **Grade with `images=true`, `categories=full`.**
**Status: final.**

**New files**

- `ruffle-tests/tests/swfs/regression/cached_button_low/` (`test.swf`, `test.toml`, `output.txt`, `output.expected.png`). The patch is a `git diff --binary`, so it carries the SWF and the picture. It also has the fixture's line in `regression/README.md`.
- `SWFRecompDocs/plans/session33-fanout-reports/w1-pixel-tail/make_probes.py` (writes the probes for requests 3 and 4) and the `test.toml` and `output.txt` of those probes. `.gitignore` covers `*.swf` there, so the SWFs are not committed: run the script.

## Verdicts

1. **No headline row flips.** Five of the twelve rows with a golden have one that is not Flash's, or not shown to be. The other seven are held by the curve scan or by text, which belong to other slots.
2. **Landed: a cached object at quality LOW.** It was found with the Flash LOW capture of `avm2_button`. Flash draws a `cacheAsBitmap` object in one band, not in the stage's 16 strips, and fills the `opaqueBackground` of an object without strokes on whole px, both ends included. That picture goes from 784 wrong channels to **0** and is now `regression/cached_button_low`. One px of `regression/avm2_turned_vary_low` also becomes Flash's.
3. **`avm2_button` (274) has no text.** It is a disc of 50 px radius. All 137 wrong px are curve edges at HIGH, mostly one sub-pixel each.
4. **`acid-blend-2`: the turned blend layer is not misplaced.** The same ellipse without a blend is as wrong as the one with it. It is the HIGH curve scan again. A rule that reads curves a quarter sub-row lower removes 36 % of the wrong sub-pixels, but it is not exact, so it is a finding for `w1-high-curves` and not in the patch.
5. **Four `flash_fixes` candidates, none ready to swap today.** `fills_and_lines` and `acid-color-0` have Flash captures, but ours still differs from them. The two `*_scales_with_screen` rows need a capture of the scaled window.
6. **Viewport scale:** without the viewport we equal Flash exactly (0 channels) on all four scaled filter rows. The scaled rule is Ruffle's, and no Flash picture of a scaled window exists yet.
7. **AVM2 twip rounding:** the probe is built. Our AVM1 and AVM2 renderers disagree on 66 of its 96 cells, so one capture decides it.

## The rows

"LNX" and "WIN" are Flash Player 32 captures on Linux and Windows. Counts are channels.

| row | before | after | golden | first cause | owner | what finishes it |
|---|---|---|---|---|---|---|
| `visual/drawing_api/fills_and_lines` | 34,606 | 34,606 | **Ruffle's** (36,155 from LNX, 52,367 from WIN, more than 2 levels) | golden; then one gradient step in the radial fills, and 4 px at a stroke end, (97..99, 350..351) | gradient ramp; `lqs_*` | swap the golden and fix the ramp step: ours is 256 from LNX, 5,923 from WIN |
| `visual/filters/drop_shadow_scales_with_screen` | 1,200 | 1,200 | Ruffle's; Flash at this window size unknown | 600 px on the diamond's edge | none known | request 1 |
| `visual/filters/blur_scales_with_screen` | 73,025, max 42 | same | Ruffle's; same | the blur of the whole tile | none known | request 1 |
| `visual/cache_as_bitmap/avm2_button` | 274 | 274 | Flash (upstream commit 1c6f7fef2) | disc edge at HIGH, 137 px | HIGH curve scan, `w1-high-curves` | the exact curve rule |
| `from_shumway/acid/acid-blend-2` `output.10` | 1 channel | same | Flash | px (261, 208): red 80, Flash 211 | HIGH curve scan, `w1-high-curves` | the exact curve rule |
| `avm2/loader_events` | 188 | 188 | not Flash (Ruffle's pixel-centre sampling) | edge of a 100 px disc | golden | request 2 |
| `from_shumway/acid/acid-color-0` | 24,524 | 24,524 | **Ruffle's** (26,477 from LNX, 23,610 from WIN, more than 3 levels) | golden; then the edges of "ABC" and "Hello" and the chroma of a JPEG | text slot; JPEG decoder | swap the golden after the text fix: ours is 4,133 from LNX, 11,562 from WIN |
| `visual/filters/drop_shadow_angles` | 717 | 717 | Flash LNX (WIN is 176 away) | single source px of a 1 px curved stroke, spread by the shadow | LOW curve scan, `w1-high-curves` | see "Filter rows" |
| `visual/filters/blur_size_grows` | 45 | 45 | Flash LNX (WIN is 39 away) | 15 px of a 5 px stroked circle | same | same |
| `visual/filters/drop_shadow` | 2,805 | 2,805 | Flash LNX | labels (648 px); the rest, 270 px, comes from the same stroke as `drop_shadow_angles` | text slot; curve scan | text first |
| `visual/filters/glow` | 2,259 | 2,259 | Flash LNX | the same | the same | the same |
| `visual/filters/bevel` | 4,638 | 4,638 | Flash LNX | labels (1,532 px); the rest is **17 single px** | text slot; curve scan | text first |
| `regression/avm2_graphics_runtime`, `avm2_morph`, `avm2_timeline_solid` | no picture graded | same | none | no golden; `test.toml` allows 255 levels | none | request 5 |

Our renders of nine rows (all but `drop_shadow`, `glow` and `bevel`) are byte-identical to CI's exported pictures, so these counts are CI's. All traces pass.

## What the patch does

All of it applies at quality LOW only.

- `render_webgpu.c`, `lowq_scan_band`: a draw inside a cached object is scanned without strips. AVM1 marks such draws in the matrix (`cab_snap_in_place`, m[11]). AVM2 counts them (`render_webgpu_hq_cached`, which did nothing at LOW). The disc of the capture: 4 px wrong with the stage's strips, 0 without.
- `tag.c`, `cab_bg_whole_px`: the background box of a cached object whose shapes have no stroke. Its corners round like path points, and both ends are filled: 12.5..112.5 gives 12..112. The snap of a cached parent is taken off too; before, the outer red box stuck out by one row and one column.
- With a stroke the old outward rule stays. `visual/opaque_background` (35.5..250.5 gives 35..251) needs it.

**Limits.** The background rule rests on one capture. The same capture shows the bands for a cached object *inside* another cached object. A cached sprite directly on the root is still scanned in strips in AVM1, because its matrix has no mark at LOW; request 4 decides that. `avm2_button` has no ActionScript code in it, so `tag.c` draws it. The AVM2 half of the band rule is shown by one px only: (201, 617) of `avm2_turned_vary_low`, white before and `f0c030` now, as in Flash's picture.

## Findings for `w1-high-curves`

**HIGH.** An offline copy of our scan reproduces our picture of `avm2_button` exactly (0 px), so it can be used to try rules. I tried it on the disc and on ten ellipses of `acid-blend-2` (5 frames, with and without a blend). Wrong sub-pixels, all eleven cases:

| curves read lower by | total | disc alone |
|---|---|---|
| 0 (now) | 2,878 | 180 |
| 1/4 sub-row | 1,848 | 105 to 119 for 0.19 to 0.25 |
| 1/2 sub-row | 1,849 | not the best |

- Every ellipse gets better. For example frame 10: without a blend 465, 295, 242; with it 636, 420, 374.
- Straight edges must stay as they are: `avm2/graphics_draw_triangles` is exact today.
- Rounding points to 1/4 px (ties to even, translation apart) and the step of 1/(2h) are both still the best of those tried. Halving the curve first (1 to 3 times) does not help. Strips make no difference here.

**Filter rows at LOW.** The filters are right; the source under them has single wrong px.

- `drop_shadow_angles`, `drop_shadow` and `glow` share one shape: a 1 px stroke (`ffff99`) with 52 edges. In `drop_shadow_angles` we paint (446, 32), (116, 38), (359, 130) and (29, 136), where Flash paints nothing.
- `blur_size_grows` has a circle with a 5 px stroke. Flash paints and we do not: (199, 50) (299, 50) (188, 58) (189, 58) (310, 58) (111, 160) (387, 160). We paint and Flash does not: (210, 50) (181, 58) (317, 58) (118, 126) (380, 126) (113, 150) (385, 150) (329, 300).
- `bevel`, without labels: (210, 276) (424, 72) (210, 71) (453, 276) (94, 579) (424, 277) (181, 277) (453, 71) (210, 480) (389, 201) (389, 406) (94, 375) (146, 201) (146, 406) (94, 170) (181, 72) (146, 610).
- I did not find the rule. `lqs_*` is unchanged.

## Viewport scale

- **Ours:** a blur of `b` becomes `(b - 1) * s + 1`, and a distance `d` becomes `d * s`. `s` is the stage scale only, never the object's own.
- **Ruffle's source** does the same. Its commit 88a9c74ee says this "matches FP's behavior"; that is the only evidence for the scaled case.
- `visual/filters/glow_pass_scaling` passes with 0 and equals both platforms, but it scales passes, not the window.
- With the viewport removed, `drop_shadow_scales`, `blur_scales`, `any_blur_scales` and `displacement_map_scales` are all 0 channels from LNX, and LNX equals WIN.
- With it, `any_blur_scales` passes with 0 and `displacement_map_scales` passes (largest difference 1) against their goldens; the other two differ.

## `flash_fixes` candidates

| test | golden to LNX / WIN | ours to LNX / WIN | LNX to WIN | swap now? |
|---|---|---|---|---|
| `visual/drawing_api/fills_and_lines` (more than 2 levels) | 36,155 / 52,367 | 256 / 5,923 | 5,523 | no: would still fail by 256 |
| `from_shumway/acid/acid-color-0` (more than 3 levels) | 26,477 / 23,610 | 4,133 / 11,562 | 7,183 | no: would still fail |
| `drop_shadow_scales_with_screen`, `blur_scales_with_screen` | not captured at this window size | not captured | | after request 1 |

Captures: `session28-fanout-reports/lowq-recapture/png/visual__drawing_api__fills_and_lines__output.low.png`, `session32-fanout-reports/pre-launch-oracles/win-vs-lnx/from_shumway__acid__acid-color-0.{lnx,win}.png`.

## Checks

- **HIGH and no-graphics cannot move.** `tag.c` and `render_webgpu.c`, compiled for HIGH (with and without `SWF_AVM2`), and `tag.c` compiled for no-graphics, give byte-identical code and data before and after. No no-graphics run is needed.
- **Rows at LOW, before against after, same box** (`render_canary.py`): 148 tests, 179 pictures. They are the 34 LOW rows of the whole corpus that use `cacheAsBitmap` or `opaqueBackground`, all LOW rows of the standing canary list, and the three LOW rows with `scrollRect` that neither has. 177 pictures are identical and 2 moved, both towards Flash (ledger). No trace status changed.
- **HIGH rows of the standing list** were not rendered again, because their code is identical.
- **Regression suite:** the LOW picture rows above. The rest of the suite was not run.
- **Headline rows** on the delivered tree: every picture that has a "before" is identical to it, and the counts are those in the table. `acid-blend-2` `output.15`, `.20`, `.26` and `.40` still pass.

## Expected-flip ledger

- **Trace:** none.
- **Pixels, new row:** `regression/cached_button_low` passes, budget 0.
- **Pixels, pass to fail or fail to pass:** none.
- **Pixels, moved without a status change:** `regression/avm2_turned_vary_low`, one px, now Flash's. More than 3 levels from the golden: 929 channels before, 926 after.

## Not finished

- **Exact curve rule, HIGH and LOW:** `w1-high-curves`, with the findings above.
- **AVM1 cached sprite on the root:** if request 4 shows one band, mark the root's matrix at LOW as well (`cab_snap_world`, `cab_snap_root_leaf`). m[11] cannot be reused there, because the LOW shader reads it as "skip the shift".
- **AVM2 twip rounding:** if request 3 shows AVM2 like AVM1, take the rounding out of the composed translation in `mat_mul` (`avm2_display.c`) for the LOW snap only, as `g_tsnap_raw` does in `tag.c`.
- **Gradient step in `fills_and_lines`:** the radial entries are one ramp step (3 levels) off. I did not look for the rule.

## New unclaimed leads

1. The uncached `opaqueBackground` may follow the same rule as the cached one: corners rounded, both ends filled, plus the stroke's reach. That one rule gives all three boxes known from Flash (35..251, 272..488, 12..112). A shape without a stroke, not cached, at a fractional place would show it.
2. `avm2_button` runs through `tag.c` because it has no ABC block. Any "AVM2" picture without ActionScript code tests the AVM1 renderer.

## LOCAL ORACLE REQUESTS

1. **Scaled window**, LNX and WIN, frame 1, each at its own quality: `visual/filters/drop_shadow_scales_with_screen` (800x400), `blur_scales_with_screen` (400x400), `any_blur_scales_with_screen` (160x160), `displacement_map_scales_with_screen` (800x400). `direct_shot.py` takes the window size from the SWF. It needs a `--window WxH` option that sets the pinned window's size and the crop, with `Stage.scaleMode` left at `showAll`. Check that the picture fills the window before comparing. Decides both rows, and the `(b - 1) * s + 1` rule.
2. `avm2/loader_events/test.swf` with `loadable.swf` beside it, LOW, after the loads finish, LNX and WIN. Earlier LOW captures are blank. (Session 32's request 2, still open.)
3. `w1-pixel-tail/avm1_twip_round` and `avm2_twip_round`, LOW, frame 1, LNX and WIN. Run `python3 SWFRecompDocs/plans/session33-fanout-reports/w1-pixel-tail/make_probes.py` first.
4. `w1-pixel-tail/avm1_cached_disc_low`, LOW, frame 1, LNX and WIN. Written by the same script: discs that are not cached, cached on the root, and cached one level down, with and without a background.
5. `regression/avm2_graphics_runtime`, `regression/avm2_morph`, `regression/avm2_timeline_solid`, frame 1, at their own quality (HIGH), LNX and WIN: goldens for three fixtures that have none.
