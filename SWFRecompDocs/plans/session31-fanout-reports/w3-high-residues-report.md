> **Superseded in part.** Item 1 and the patch are replaced by `w3-minified-bitmaps-report.md` / `.patch`: the sampler below was fitted on a LOW
> recording. Do not apply `w3-high-residues.patch`. Items 2 to 5 stand.

# s31 w3-high-residues: Flash's minified bitmap fills at HIGH, and the other HIGH rows whose golden is Flash

Developed against `e0f9142bf`; the patch is on `301c80c6` (merged after the last full A/B; that commit only changes AVM1 member gating). Upstream Ruffle corpus `a2040c9aea45a91f73cfef708bf5f8a9b74446a4`.

New files:
- `SWFRecompDocs/plans/session31-fanout-reports/w3-high-residues-report.md` (this file)
- `SWFRecompDocs/plans/session31-fanout-reports/w3-high-residues.patch`
- `ruffle-tests/tests/swfs/regression/avm2_bitmap_paint_snap/{Test.as,test.swf,test.toml,output.txt,output.expected.png}`
- `ruffle-tests/tests/swfs/regression/avm2_tight_quadratics/{Test.as,test.swf,test.toml,output.txt,output.expected.png}`

The patch is a `--binary` diff. It also re-pins four `avm2_stroke_curve_scale_*` budgets downwards, adds two rows to `regression/README.md`
(and notes there that `avm1_lines_in_open_fill` is now confirmed by its capture), and adds three canary rows.

## Verdicts

**No corpus row changes status.** Item 1 is solved: `acid-bitmap-fill` drops from 5,903 to 8 channels over tolerance 64. None of the
seven failing headline rows flips; each has a measured reason below.

| # | item | verdict |
|---|---|---|
| 1 | Bitmap paint follows the ¼-px snap at every scale | **GO.** The exception is gone and `acid-bitmap-fill` holds: total error 3,278,682 → 3,419. What was off was Flash's sampler for minified fills |
| 2 | `acid-scale`: emit curve control points | **NO-GO at 4 samples.** The fitted rule takes 45 channels to 1, never 0. A cheaper part landed: finer round caps and joins |
| 3 | `graphics_draw_triangles` | **NO-GO.** Flash's edge levels are 16-sample coverage (159 = 255 · 10/16). Four samples cannot give them |
| 4 | `avm1_color` | **Rule found, NO-GO on cost.** Flash rounds the cached surface down before compositing it |
| 5 | `Video-EmbedSquareTest` | **Not a video bug.** All 1,818 channels are one line of text; a lead for a text slot |
| 5 | `avm2_button`, `acid-mask`, `acid-image` | **NO-GO.** 16-sample coverage |
| 5 | `bitmapbuttons` | **NO-GO.** 14 pixels in a translucent JPEG shadow |

**Grading:** `images=true`, `categories=full` (`avm2_display.c` is touched). The recompiler is not touched. `action.c` and `avm2_display.c`
also compile without graphics, so add the no-graphics leg to the final run.

**Browser:** nothing to mirror. It compiles the same `render_webgpu.c` with 4 samples, so it gets all of this. I did not run a browser. A
minified smoothed fill now reads up to 64 texels per fragment (level 3); every other fill costs what it did.

## Item 1: what Flash does with a minified bitmap fill

A smoothed fill (0x40 / 0x41) that is drawn smaller than 1:1 is not filtered. Flash reads the nearest texel of a mip level:

- Mip texel = floor(sum of 2 × 2 texels / 4), per channel, level by level.
- wu, wv = texels stepped per device pixel for u and v (vector lengths). Level = floor(log2(min(wu, wv))).
- The paint origin is the object's translation rounded to a **whole** pixel (195.45 → 195), not to the ¼-px grid.
- The sample point is the pixel centre moved by (wu − |A| − |C|)/2 texels in u, and likewise in v. This is 0 for an unrotated fill.
- A coordinate exactly on a texel edge reads the lower texel.
- The edges of an axis-aligned rectangle go to whole pixels too (195.45 → 195, 337.45 → 337, 504.4 → 504).

**The evidence is one capture**: the eight panels of `acid-bitmap-fill` (scales 1/2.6 to 1/12; one flipped, one skewed, one rotated 45°).
Seven are pixel-exact inside. Nearly all of what is left is the skewed one. The half-scale fill of `avm2/graphics_bitmaps` is now pixel-exact
too (2,355 → 0 channels), but that does not confirm the sampler: with `SWF_HIGH_MIP=0` it renders the same.

`bitmap_paint_snap.lnx.png` gave two more rules: a repeating smoothed fill wraps at the tile seam, and its result is cut to 8 bits rather than
rounded. The probe now matches Flash to 1 level everywhere (2,277 channels, all edge coverage; 5,037 were off by more on master). It has no
minified fill, so the sampler's only guard is `acid-bitmap-fill`: with `SWF_HIGH_MIP=0` that row fails (6,046 against 6,000).

**Limits, all because no capture covers them.** Whole-pixel edges apply only to a rectangle standing alone. Levels stop at 3. A bitmap whose
size does not halve evenly down to the level keeps the old bilinear sampler. `SWF_HIGH_MIP=0` turns the sampler off.

## Item 2: tight curves under a non-uniform matrix

Flash offsets the curve's **control polygon** with full miters and rounds the offset points to ¼ px. On `acid-scale` it splits the outer side
once at t = ½ and leaves the inner side whole. Of the 45 channels, 41 are the inner side of the tight ends, 1 is an outer tip, 3 are square
corners. In a CPU model:

- With 16 samples the rule gives 0 channels over tolerance 130.
- With our 4 samples pixel (420, 158) stays at 64 against Flash's 223, at every row shift I tried (0, 13/256, 1/8 px).

The `tight_quadratics` cells do not agree on one split criterion either: turns up to about 62–90° want no split, 100–160° want one or two
on the outer side, 168–175° want one on each side. **Completion mechanism:** 8 or more samples, then the control points beside
`stroke_centre_data`.

**What landed instead.** The same capture shows our round caps as polygons under a scaled clip. `gfx_arc_segments` (AVM2) and
`drawing_arc_segments` (AVM1) now use 0.3 of lyon's arc tolerance at HIGH. I also tried 0.1: it is closer still under scale, but it moves the
unscaled rows away from Flash by up to 5%.

| FP32-golden row | total error before → after |
|---|---|
| `avm2_tight_quadratics` | 1,283,094 → 1,023,963 |
| `avm2_stroke_curve_scale_s16_w16_k0` | 3,755,724 → 3,272,018 |
| `avm2_stroke_curve_scale_s16_w16_k1` | 2,380,500 → 1,894,870 |
| `avm2_stroke_curve_scale_s1s4` | 1,191,950 → 1,068,090 |
| `avm2_stroke_curve_scale_s16_w4_k0` | 892,983 → 888,335 |

## Item 3: `avm2/graphics_draw_triangles`

Flash's edge levels are 159, 95, 47, 207, 175 and 79, which are 255 × 10, 6, 3, 13, 11 and 5 sixteenths. So this is plain 16-sample coverage
of a diagonal, not something `drawTriangles` does. Ours can only be 0, 64, 128, 191 or 255.

## Item 4: `visual/cache_as_bitmap/avm1_color`

Flash's cached surface stores floor(coverage × colour) and floor(coverage × 255) as bytes, and then composites those bytes. Half coverage of
34 over white is 17 + 128 = 145; a quarter is 8 + 192 = 200. That gives every level in the golden. We draw the cached clip straight into the
4-sample target, where the same edge is 144.5 and the resolve picks 144 on some edges and 145 on others. **Completion mechanism:** a real
offscreen surface per cached clip, resolved with floor and then composited. That is one extra render pass per cached clip per frame unless
the surface persists, which is too much for one row at 1 level.

## Item 5

- **`Video-EmbedSquareTest`**: the video is exact. All 606 differing pixels are in the text line `- xtrace enabled -` (x 144–258, y 4–12),
  where our glyph advances are too narrow.
- **`avm2_button`** (260 px), **`acid-mask`**, **`acid-image`** (233 px): coverage levels again. `acid-image` still has 356 channels at the
  ideal sample shift (the s31 `w2-high-sample-bias` report), against a budget of 9.
- **`bitmapbuttons`**: 14 px in the translucent drop shadow of a 1:1 JPEG3 bitmap.

## Before / after

Same box, same expected images. "Before" is clean `origin/master` (`2ee94059`); "after" is this patch on it. All traces pass on both sides.

| comparison | budget | before | after | status |
|---|---|---|---|---|
| `from_shumway/acid/acid-bitmap-fill` | t12 70000 | 63,095 | 69 | pass → pass |
| | t32 20000 | 19,718 | 22 | |
| | t64 6000 | 5,903 | 8 | |
| | t128 300 | 284 | 0 | |
| `from_shumway/acid/acid-scale` | t130 0 | 45 | 45 | fail |
| `avm2/graphics_draw_triangles` | t1 0 | 978 | 978 | fail |
| `visual/cache_as_bitmap/avm1_color` | t0 0 | 230 | 230 | fail |
| `from_gnash/misc-ming.all/Video-EmbedSquareTest` | t5 0 | 1,818 | 1,818 | fail |
| `visual/cache_as_bitmap/avm2_button` | t1 0 | 520 | 520 | fail |
| `from_shumway/acid/acid-image` | t11 9 | 461 | 461 | fail |
| `from_shumway/acid/acid-mask` output.01 / .05 / .10 | t4 20 | 8,406 / 7,222 / 6,164 | same | fail |
| `from_shumway/bitmapbuttons` | t4 0 | 39 | 39 | fail |
| `regression/avm2_bitmap_paint_snap` | t1 0 | 5,037 | 0 | new, fail → pass |
| `regression/avm2_tight_quadratics` | t64 4578 | 5,778 | 4,578 | new, fail → pass |

## Gates

- **HIGH, whole corpus** (at `e0f9142bf`): 345 comparisons that exist on both sides, 329 byte-identical, 11 closer, 4 further, no status or trace
  change. Total error 41.35M → 36.95M. The brief says about 356; I did not download `audio`, `stage3d` or `from_avmplus`. The stroke rows were re-run
  after the last source change (0.1 → 0.3 arc step). The other rows ran at 0.1, which touches every arc that 0.3 does.
- **LOW**: the shader text and the compiled code of the LOW build are the same as master's, apart from line numbers, one empty function call, and
  two multiplications by 1. 141 LOW comparisons in 111 tests rendered byte-identical.
- **Canary list plus stroke and bitmap rows on `2ee94059`**: 252 tests, no pass → fail, no trace change. Every PNG that moved is in this report.
- **`regression` suite**: every HIGH image row is in the first gate. The LOW and trace-only fixtures outside the canary list were not run.
- **No-graphics**: 10 drawing and hit-test tests. 9 pass; `movieclip_hittest_shapeflag` differs on the same 4 lines as master (it is on the ignore list).
- I compiled with `-O0` for speed. The changed rows I re-ran at the normal `-O2` are byte-identical.

## Rows that move away from Flash

Four, all still inside their budgets. All come from the finer round caps and joins.

| comparison | total error | outliers |
|---|---|---|
| `from_shumway/acid/acid-shapes` | 2,093,972 → 2,103,863 (+0.5%) | t3 102,717 → 102,944; t16 47,633 → 47,867; t32 14,156 → 14,312; t64 1,621 → 1,643; t128 18 → 18 |
| `regression/avm1_drawapi_stroke_snap` | 89,787 → 89,847 | t2 2,418 → 2,424 |
| `regression/avm2_drawapi_stroke_snap` | 98,379 → 98,589 | t2 2,532 → 2,532 |
| `regression/avm2_stroke_translucent_round` | 38,940 → 39,088 | t16 889 → 895 |

Closer without a flip, besides the tables above: `avm2/graphics_bitmaps` (57,781 → 47,677), `avm2/displayobject_getbounds_shape`
(317,245 → 301,689), `regression/avm1_drawing_stroke_scale` (408,423 → 394,950), `regression/avm1_stroke_hinting_caps` (237,408 → 236,736), and
by a few levels `avm2/graphics_bitmap_fill` and `regression/avm1_stroke_seam_caps`.

## Expected-flip ledger

| axis | row | expected |
|---|---|---|
| trace | every row | no change |
| pixel | every existing row | no status change |
| pixel | `regression/avm2_bitmap_paint_snap` output | NEW, pass |
| pixel | `regression/avm2_tight_quadratics` output | NEW, pass (pinned budgets) |
| trace | `regression/avm2_bitmap_paint_snap`, `regression/avm2_tight_quadratics` | NEW, pass |

Still failing, with the same counts: `graphics_draw_triangles` 978, `Video-EmbedSquareTest` 1,818, `acid-image` 461, `acid-mask`
8,406 / 7,222 / 6,164, `acid-scale` 45, `bitmapbuttons` 39, `avm1_color` 230, `avm2_button` 520.

## New unclaimed leads

- **LOW probably needs the same minified sampler.** I did not measure it; LOW belongs to `w3-low-residues`.
- `BitmapData.draw` with smoothing goes through the CPU rasteriser (`avm2_cpu_raster.c`), which does not have the mip rule.
- `Video-EmbedSquareTest`: the text advances above.
- The arc step is fixed in local space. A step chosen from the device scale would take the rest of the gain without the unscaled cost.
- Timeline strokes (recompiler, `strokeArcSegments`) still use lyon's arc step. The recompiler does not know the quality.

## flash_fixes candidates

None. Every golden used here is already Flash.

## LOCAL ORACLE REQUESTS

One FP32 HIGH capture of smoothed `beginBitmapFill` at reduced scale would settle the limits of item 1:

1. A circle, a triangle and an L-shape filled at scale 0.4 and at a .45 translation: do non-rectangular edges go to whole pixels?
2. Bitmaps of 33 × 33 and 50 × 30 at scales 0.4 and 0.2: how are odd-sized mips built?
3. A 256 × 256 bitmap at scale 1/20: is there a level 4?
4. Scales 0.6, 0.8 and 0.95, and a clip nested in a clip with .3 px translations on both: is the paint origin the rounded sum?
