# w1-pixel-tail: the other failing pictures, row by row (SECOND DELIVERY)

Session 33, wave 1, slot `w1-pixel-tail`. Diagnosis, plus four proved fixes. Base: `origin/master` `93dea42f`, merged into the branch.
Upstream Ruffle: `8ac301c9348f11229d988b301eec4727d758e2fe`. **Grade with `images=true`, `categories=full`.**
**Status: final.**

The first delivery (cached objects at LOW, `regression/cached_button_low`) is already on master. The patch holds only what came after it, made from the coordinator's captures in `wave-1-captures/w1-pixel-tail/`.

**New files** (all under `ruffle-tests/tests/swfs/regression/`; the patch is a `git diff --binary`, so it carries them)

- `cached_disc_low/`, `lowq_twip_round/`, `lowq_avm2_twip_round/`: each `test.swf`, `test.toml`, `output.txt`, `output.expected.png`.

Beside this report: `w1-pixel-tail/make_probes.py`, which writes every probe. Its SWFs are not committed (`.gitignore`), so run the script.

## Verdicts

1. **AVM2 rounds like AVM1 at LOW: landed.** The probe goes from 5,208 wrong channels (66 of 96 cells) to **0**.
2. **Displacement map in a scaled window: landed.** 2,615 wrong channels to **0** against Flash. **The row's golden is Ruffle's and now fails, so swap it in the same commit.**
3. **Cached sprite on the root, at LOW: landed.** Flash draws it in one band, and also a root sprite that only has an `opaqueBackground`. The probe goes from 12 wrong channels to **0**. `blur_size_grows` drops from 45 to **27** with it.
4. **The scaled blur rule is right.** `(b - 1) * s + 1` turns 10 into 19, and Flash's ramp in the capture rises by 255/19 per px. What differs is the outline under the blur: Flash draws it **18 px** wide, we draw 20. At native size both draw 10. The rule is not known; request 1 asks for a probe.
5. **Two goldens are wrong and we equal Flash (0 channels):** `drop_shadow_scales_with_screen` and `avm2/loader_events`. With `displacement_map_scales_with_screen` that makes three swaps that pass at once (the third with this patch).
6. **`avm2_button` (274) has no text.** It is a disc of 50 px radius; all 137 wrong px are curve edges at HIGH.
7. **`acid-blend-2`: the turned blend layer is not misplaced.** The same ellipse without a blend is as wrong as the one with it. It is the HIGH curve scan.
8. **No headline row passes without a golden swap.** What is left belongs to the curve scan and to text.

## The rows

"LNX" and "WIN" are Flash Player 32 captures on Linux and Windows. Counts are channels over the row's tolerance. "Before" is clean master at the start of the slot.

| row | before | after | golden | first cause | owner | what finishes it |
|---|---|---|---|---|---|---|
| `visual/drawing_api/fills_and_lines` | 34,606 | 34,606 | **Ruffle's** (36,155 from LNX, 52,367 from WIN, more than 2 levels) | golden; then one gradient step in the radial fills, and 4 px at a stroke end, (97..99, 350..351) | gradient ramp; `lqs_*` | swap the golden and fix the ramp step: ours is 256 from LNX, 5,923 from WIN |
| `visual/filters/drop_shadow_scales_with_screen` | 1,200 | 1,200 | **Ruffle's** (1,200 from LNX) | golden; ours is 0 from LNX | golden | swap it |
| `visual/filters/blur_scales_with_screen` | 73,025, max 42 | same | **Ruffle's** (63,106 from LNX) | golden; then the outline's width, 20 px for Flash's 18 (ours is 74,289 from LNX, max 27) | stroke width at LOW | request 1, then swap |
| `visual/cache_as_bitmap/avm2_button` | 274 | 274 | Flash (upstream commit 1c6f7fef2) | disc edge at HIGH, 137 px | HIGH curve scan, `w1-high-curves` | the exact curve rule |
| `from_shumway/acid/acid-blend-2` `output.10` | 1 channel | same | Flash | px (261, 208): red 80, Flash 211 | HIGH curve scan, `w1-high-curves` | the exact curve rule |
| `avm2/loader_events` | 188 | 188 | **Ruffle's** (188 from LNX) | golden; ours is 0 from LNX | golden | swap it |
| `from_shumway/acid/acid-color-0` | 24,524 | 24,524 | **Ruffle's** (26,477 from LNX, 23,610 from WIN, more than 3 levels) | golden; then the edges of "ABC" and "Hello" and the chroma of a JPEG | text slot; JPEG decoder | swap the golden after the text fix: ours is 4,133 from LNX, 11,562 from WIN |
| `visual/filters/drop_shadow_angles` | 717 | 717 | Flash LNX (WIN is 176 away) | single source px of a 1 px curved stroke, spread by the shadow | LOW curve scan, `w1-high-curves` | see "Filter rows" |
| `visual/filters/blur_size_grows` | 45 | **27** | Flash LNX (WIN is 39 away) | 9 px of a 5 px stroked circle | same | same |
| `visual/filters/drop_shadow` | 2,805 | 2,805 | Flash LNX | labels (648 px); the rest, 270 px, comes from the same stroke as `drop_shadow_angles` | text slot; curve scan | text first |
| `visual/filters/glow` | 2,259 | 2,259 | Flash LNX | the same | the same | the same |
| `visual/filters/bevel` | 4,638 | 4,638 | Flash LNX | labels (1,532 px); the rest is **17 single px** | text slot; curve scan | text first |
| `regression/avm2_graphics_runtime` | no golden | 20 | Flash, on master now | 10 px at round stroke ends | HIGH curve scan | the curve rule |
| `regression/avm2_morph` | no golden | 0 | Flash, on master now | none (largest difference 1) | | done |
| `regression/avm2_timeline_solid` | no golden | 604 | Flash, on master now | 202 px of a circle's edge, mostly one sub-pixel | HIGH curve scan | the curve rule |

Three more rows this delivery touches:

| row | before | after |
|---|---|---|
| `visual/filters/displacement_map_scales_with_screen` | 0 from its golden, 2,615 from Flash | 2,609 from its golden, **0 from Flash** |
| `regression/lowq_avm2_twip_round` | 5,208 | **0** |
| `regression/cached_disc_low` | 12 | **0** |

## What the patch does

- **`avm2_display.c`, `avm2_tsnap_rest`** (LOW only): the whole-px snap is decided on the composed place before it is rounded to twips. A parent off the twip grid keeps the old rule, as in AVM1.
- **`render_webgpu.c`, displacement shader** (any quality, only when the window scales the stage): the map is stretched over `w * s + 1` device px instead of `w * s`. The map in the row is 175 px wide, and the errors start exactly past pixel 175, which is where that rule predicts them. The same threshold holds in x and in y.
- **`tag.c`, `render_single_object`** (LOW only): the stage's 16 strips are off for a root entry that is cached or has an `opaqueBackground`.

**Limits.** The displacement rule is known at scale 2 only. The `opaqueBackground` half of the band rule rests on 2 px of one capture. It is not applied to AVM2 objects or to nested AVM1 entries that have a background but are not cached. Windows differs from Linux in 8 px of the disc probe, all at strip rows; we follow Linux.

## Findings for `w1-high-curves`

**HIGH.** An offline copy of our scan reproduces our picture of `avm2_button` exactly (0 px), so it can be used to try rules. I tried it on the disc and on ten ellipses of `acid-blend-2` (5 frames, with and without a blend). Wrong sub-pixels, all eleven cases:

| curves read lower by | total |
|---|---|
| 0 (now) | 2,878 |
| 1/4 sub-row | 1,848 |
| 1/2 sub-row | 1,849 |

- The disc alone goes from 180 to between 105 and 119, for 0.19 to 0.25.
- Every ellipse gets better. For example frame 10: without a blend 465, 295, 242; with it 636, 420, 374.
- Not exact, so not in the patch. Straight edges must stay as they are: `avm2/graphics_draw_triangles` is exact today.
- Rounding points to 1/4 px (ties to even, translation apart) and the step of 1/(2h) are both still the best of those tried. Halving the curve first (1 to 3 times) does not help. Strips make no difference here.

**Filter rows at LOW.** The filters are right; the source under them has single wrong px.

- `drop_shadow_angles`, `drop_shadow` and `glow` share one shape: a 1 px stroke (`ffff99`) with 52 edges. In `drop_shadow_angles` we paint (446, 32), (116, 38), (359, 130) and (29, 136), where Flash paints nothing.
- `blur_size_grows`, a circle with a 5 px stroke. Flash paints and we do not: (188, 58) (189, 58) (310, 58) (111, 160) (387, 160). We paint and Flash does not: (181, 58) (317, 58) (118, 126) (380, 126).
- `bevel`, without labels: (210, 276) (424, 72) (210, 71) (453, 276) (94, 579) (424, 277) (181, 277) (453, 71) (210, 480) (389, 201) (389, 406) (94, 375) (146, 201) (146, 406) (94, 170) (181, 72) (146, 610).
- I did not find the rule. `lqs_*` is unchanged.

## Viewport scale

- **Blur and distance:** a blur of `b` becomes `(b - 1) * s + 1`, a distance `d` becomes `d * s`, and `s` is the stage scale only. Ruffle's source says the same (commit 88a9c74ee). Flash's scaled captures now confirm both: `any_blur_scales` and `drop_shadow_scales` are 0 from LNX, and the ramp in `blur_scales` has the right slope.
- **`visual/filters/glow_pass_scaling`** passes with 0, but it scales passes, not the window.
- **`blur_scales_with_screen`:** the outline is 20 px wide under scales of 0.4117 and 0.5557, times 2 for the window. Our rule gives 19.56, drawn as 20. Flash's is 18, centred on the same line. The capture resized the window just before the grab, so a width kept from before the resize is possible too.

## `flash_fixes` candidates

| test | golden to LNX / WIN | ours to LNX / WIN | swap now? |
|---|---|---|---|
| `visual/filters/drop_shadow_scales_with_screen` | 1,200 / not captured | **0** / not captured | **yes** |
| `avm2/loader_events` | 188 / not captured | **0** / not captured | **yes** |
| `visual/filters/displacement_map_scales_with_screen` | 14,647 (2,615 above 2 levels) / not captured | **0** / not captured | **yes, with this patch** |
| `visual/filters/blur_scales_with_screen` | 63,106 / not captured | 74,289 / not captured | the golden is wrong, but the row still fails |
| `visual/drawing_api/fills_and_lines` (more than 2 levels) | 36,155 / 52,367 | 256 / 5,923 | still fails by 256 |
| `from_shumway/acid/acid-color-0` (more than 3 levels) | 26,477 / 23,610 | 4,133 / 11,562 | still fails |

Captures: `session33-fanout-reports/wave-1-captures/w1-pixel-tail/` for the first four, `session28-fanout-reports/lowq-recapture/png/visual__drawing_api__fills_and_lines__output.low.png`, `session32-fanout-reports/pre-launch-oracles/win-vs-lnx/from_shumway__acid__acid-color-0.{lnx,win}.png`.

## Checks

- **Every LOW picture row in the downloaded corpus, before against after, same box** (`render_canary.py`): all suites but `from_avmplus`, 284 LOW rows and 3 HIGH rows near the change, 287 tests, 406 pictures. 402 are identical and 4 moved (ledger). No trace status changed. This ran before the last merge of master; "before" is master with the first delivery.
- **HIGH:** `tag.c` compiled for HIGH and for no-graphics is byte-identical before and after. `render_webgpu.c` changes only in the displacement shader, which gives the old formula when the window does not scale. `avm2_display.c` adds zeros at HIGH. The other HIGH rows were not rendered; CI covers them.
- **No-graphics:** nothing in the patch acts there.
- **Regression suite:** the LOW picture rows and three HIGH ones, above. The rest of the suite was not run.
- **Delivered tree, after the merge:** 27 tests again: every headline row, the scaled rows, the displacement rows, all fixtures of this slot, `visual/opaque_background` and `avm2_turned_vary_low`. All counts are those in the tables, and the rows named as 0 from Flash are 0. `acid-blend-2` `output.15`, `.20`, `.26` and `.40` still pass.

## Expected-flip ledger

- **Trace:** none.
- **Pixels, new rows that pass, budget 0:** `regression/cached_disc_low`, `regression/lowq_twip_round`, `regression/lowq_avm2_twip_round`.
- **Pixels, pass to fail unless its golden is swapped:** `visual/filters/displacement_map_scales_with_screen` (2,609; 0 with the Flash picture).
- **Pixels, fail to pass once their goldens are swapped:** `visual/filters/drop_shadow_scales_with_screen`, `avm2/loader_events`.
- **Pixels, better but still failing:** `visual/filters/blur_size_grows`, 45 to 27.

## Not finished

- **Outline width in a scaled window** (`blur_scales_with_screen`): request 1.
- **Exact curve rule, HIGH and LOW:** `w1-high-curves`, with the findings above.
- **Gradient step in `fills_and_lines`:** the radial entries are one ramp step (3 levels) off. I did not look for the rule.

## New unclaimed leads

1. The uncached `opaqueBackground` may follow the same rule as the cached one: corners rounded, both ends filled, plus the stroke's reach. That one rule gives all three boxes known from Flash (35..251, 272..488, 12..112). A shape without a stroke, not cached, at a fractional place would show it.
2. `avm2_button` runs through `tag.c` because it has no ABC block. Any "AVM2" picture without ActionScript code tests the AVM1 renderer.

## LOCAL ORACLE REQUESTS

1. `w1-pixel-tail/scaled_strokes_low`, LOW, frame 1, LNX, in windows of 640x240 (native), 960x360 and 1280x480 (`direct_shot.py --window`). Written by `make_probes.py`. It has a 20 px outline under eight scales, plain, cached and blurred. If possible also once with the window at its final size from the start, to rule out the late resize.

Requests 1 to 5 of the first delivery are answered.
