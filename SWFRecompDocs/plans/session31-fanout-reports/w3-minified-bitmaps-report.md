**Pushed to `fanout/w3-high-residues`, the only branch this session may push to.** No `fanout/w3-minified-bitmaps` branch exists.

# s31 w3-minified-bitmaps: Flash's sampler for minified bitmap fills, at LOW and HIGH

`w3-minified-bitmaps.patch` is on `4335a51e` and **replaces `w3-high-residues.patch`; apply only this one.** Item 1 of
`w3-high-residues-report.md` is superseded; its items 2 to 5 stand. Upstream Ruffle corpus `a2040c9aea45a91f73cfef708bf5f8a9b74446a4`.

New files:
- `SWFRecompDocs/plans/session31-fanout-reports/w3-minified-bitmaps-report.md` (this file), `w3-minified-bitmaps.patch`
- `ruffle-tests/tests/swfs/regression/{avm2_bitmap_paint_snap,avm2_tight_quadratics}/` (from w3-high-residues)
- `ruffle-tests/tests/swfs/regression/{avm2_minified_bitmap_high,avm2_minified_bitmap_low}/`
- `ruffle-tests/tests/swfs/regression/{avm2_minified_bitmap_timeline_high,avm2_minified_bitmap_timeline_low,avm1_minified_bitmap_timeline_high}/`
- `ruffle-tests/flash_fixes/from_shumway/acid/acid-bitmap-fill/{output.expected.png,test.toml}`
- `ruffle-tests/upstream-reports/from_shumway/acid/acid-bitmap-fill.md`

## Verdict

**GO, at both qualities.** One comparison flips from fail to pass that the rule was not fitted on: `from_shumway/acid/acid-large` goes from
138,478 channels to byte-identical with FP32 LOW. No comparison goes from pass to fail. Every LOW row that moved moves toward FP32 LOW.

You were right about the first version: its sampler was Flash's LOW one, fitted on a LOW recording. It is gone, and so are the
whole-pixel rectangle edges it needed. FP32 HIGH draws those edges as ordinary antialiased ones.

## The rule

For a fill of type 0x40 to 0x43, timeline or runtime, drawn at 1:1 or smaller:

- **Level** = floor(log2(step)), where step is the smaller of the two texel steps per pixel. This settles non-uniform scale: panels 4, 5
  and 6 of `acid-bitmap-fill` at HIGH step 8.25 / 12.03, 6.18 / 9.01 and 7.12 / 10.55 and read levels 3, 2 and 2. It is capped by how often
  both sizes halve evenly.
- **LOW, every fill, and HIGH unsmoothed:** the nearest texel of the level. **HIGH smoothed:** bilinear inside the level, cut to 8 bits.
- **Origin:** the object's translation as the display list snapped it, level by level: whole px at LOW, ¼ px at HIGH. This holds for unsmoothed
  fills at HIGH too. What looked like an unsnapped origin there was exact ties.
- **Ties:** each step is floored to 16.16 and multiplied by the absolute pixel position. The shader does this in integers, because a bias of
  1e-4 texel already picks wrong texels.
- **Rotation, both qualities:** the sample moves by (w − |A| − |C|) / 2 texels, where w = hypot(A, C). It is 0 for an axis-aligned fill.

## Before / after (current master `4335a51e` against the patch, same box)

Channels over the test's tolerances (budget in brackets).

| comparison | quality | before | after |
|---|---|---|---|
| `acid-bitmap-fill`, new FP32 HIGH golden | HIGH | tol 2 (54): 230,604; tol 12 (0): 42,653: fail | 54; 0: **pass** |
| `acid-large` | LOW | tol 11 (0): 138,478: fail | 0, byte-identical: **pass** |
| `acid-blend-2` output.10 / .15 / .20 | HIGH | tol 20: 3,700 / 5,628 / 5,045 | 1,732 / 1,198 / 1,206 |
| `acid-blend-2` output.26 / .40 | HIGH | tol 20: 5,338 / 6,948 | 1,025 / 1,598 |
| `avm2/graphics_bitmaps` | HIGH | tol 8 (4000): 896; tol 32 (600): 470 | 560; 174 |
| `avm2/displayobject_getbounds_shape` | HIGH | tol 0 (3800): 3,164 | 3,103 |
| `regression/avm2_minified_bitmap_high` | HIGH | tol 2 (855): 89,565 | 855 |
| `regression/avm2_minified_bitmap_low` | LOW | tol 0 (486): 195,566 | 486 |
| `regression/{avm1,avm2}_minified_bitmap_timeline_high` | HIGH | tol 2 (0): 205,366 | 0 |
| `regression/avm2_minified_bitmap_timeline_low` | LOW | tol 0 (0): 264,014 | 0 |
| `regression/avm2_bitmap_paint_snap` | HIGH | tol 1 (0): 5,037 | 0 |

In the `minified_bitmap` fixtures the remaining channels are the outlines of the circle and the diagonal. Inside the shapes HIGH is within
2 levels and LOW is exact.

## Gate

511 tests, both sides, on `301c80c6`: **347 HIGH and 375 LOW comparisons, 694 of 725 result rows identical, no trace status change.** Then the merged tree:
the canary set, every mover and master's new regression tests (253 tests), no pass-to-fail. Every row that moved was then run on
`4335a51e` as well; the table and the lists below come from that.

### LOW: every row that moved, priced against FP32 LOW

| row | against its golden | against the FP32 LOW capture |
|---|---|---|
| `acid-large` | 138,478 → 0 (tol 11) | the golden is that capture |
| `acid-blend` (stays fail) | 1,107 → 8,851 (tol 11) | **9,441 → 907** |
| `acid-color-0` (stays fail) | 19,816 → 22,084 (tol 3) | **8,520 → 5,057** |

The last two look worse on CI because their goldens are not Flash's; pixel-provenance already lists both as such. Captures, under
`SWFRecomp-CC-history:SWFRecompDocs/plans/`: `session28-fanout-reports/lowq-corner-rule/flash_rest/from_shumway__acid__acid-blend__output.low.png` and
`session28-fanout-reports/w1-local-oracles/interim6-low/from_shumway__acid__acid-color-0.low.png`.

### HIGH: every row that moves away

All four come from the finer round caps of w3-high-residues, not from the sampler, and all still pass:

| row | total error |
|---|---|
| `acid-shapes` | 2,092,305 → 2,102,196 (+0.5%) |
| `regression/avm1_drawapi_stroke_snap` | 89,787 → 89,847 |
| `regression/avm2_drawapi_stroke_snap` | 98,379 → 98,589 |
| `regression/avm2_stroke_translucent_round` | 38,861 → 39,009 |

## Expected-flip ledger

Trace axis: no change, apart from five new regression rows from this slug and two from w3-high-residues, all pass.

| pixel row | expected |
|---|---|
| `from_shumway/acid/acid-large` output | **fail → pass** |
| `from_shumway/acid/acid-bitmap-fill` output | pass → pass, now against FP32 HIGH |
| `from_shumway/acid/acid-blend` output | stays fail, excess grows to about 8,500 |
| `from_shumway/acid/acid-color-0` output | stays fail, excess grows to about 22,080 |
| the seven new `regression/` rows | pass |
| `regression/avm2_stroke_curve_scale_*` (four re-pinned) | pass → pass |
| everything else | no status change |

Grade with `images=true`, `categories=full`, plus the no-graphics leg (`action.c` and `avm2_display.c` compile there too).

## acid-bitmap-fill: flash_fixes

Two entries: the FP32 HIGH capture as golden, and a `test.toml` with budgets of 54 over tolerance 2 and 0 over 12 (upstream: 70,000 over 12). I edited
`fixes.json` because you asked for it. With it come the policy entry, one line in `generate_upstream_reports.py` (it refuses unclassified
tests) and the regenerated upstream reports. `apply_flash_fixes.py --check` passes.

The tight budget rests on CI drawing the same pixels as this box. If CI differs by a few channels, widen the 54 and keep the 0.

## Checks

- `-O2` and `-O0` builds render the same on three of the new rows.
- `SWF_BITMAP_MIP=0` fails all five minified fixtures and `acid-bitmap-fill`.
- No-graphics: 10 of 11 traces pass. `avm1/movieclip_hittest_shapeflag` mismatches; it did on master too when w3-high-residues checked it (`301c80c6`).
- `avm2_thick_stroke_paint`, which landed on master meanwhile, gets closer: 4,574 → 4,406 channels over tolerance 16. Its budget is not re-pinned.

## Cost, and the browser

- **Fragments:** 4 texel reads for a smoothed fill at HIGH, 1 for everything else. The first version averaged up to 64 texels per pixel.
- **Timeline bitmaps:** mips are built once, at upload. A texture array gets them only if one of its bitmaps halves evenly, and then uses up to a third
  more memory and upload. If that would pass the size limit the array gets none, and its fills read the full-size level.
- **Runtime bitmaps:** they are uploaded per draw, so their mips are rebuilt per draw, but only when shrunk by 2 or more. An animated `BitmapData` drawn
  at 1:1 costs nothing extra. One that is redrawn small every frame costs a CPU pass over its pixels.
- **Browser:** nothing to mirror; it compiles the same `render_webgpu.c`. I did not run it in a browser and did not measure frame rates.

## Unknown

- **Magnified smoothed fills at LOW:** no capture. They keep the old sampler.
- **Minified `Bitmap` objects and video:** no capture. They are excluded from the rule and unchanged.
- **Residue:** the rotated `acid-bitmap-fill` panels 2 and 6 at LOW are 2 and 118 px off in the CPU model of the rule. At HIGH, one unsmoothed cell
  (placed at .4 + .45 px) is 76 px off in that model. I found no rule for either.

## LOCAL ORACLE REQUESTS

1. A magnified smoothed fill at LOW: ×1.5, ×3 and ×8, runtime and 0x40 / 0x41.
2. A `Bitmap` object with `smoothing` on and off at scales .75, .4 and .2, at both qualities.

## flash_fixes candidates

- `from_shumway/acid/acid-blend` `output.expected.png` ← the FP32 LOW capture above. Ours would be 907 over tolerance 11 against a budget of 348.
- `from_shumway/acid/acid-color-0` `output.expected.png` ← the FP32 LOW capture above. Ours would be 5,057 over tolerance 3 against a budget of 3.
