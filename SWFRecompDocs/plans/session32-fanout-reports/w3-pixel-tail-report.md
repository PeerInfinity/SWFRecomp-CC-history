# w3-pixel-tail: pictures that miss by a little

**NEW files:** this report and `w3-pixel-tail.patch`. No new source file, fixture or SWF.
**Changed fixtures, in the patch:** `max_outliers` of `regression/lowq_glyph_probe_df2` and `lowq_glyph_probe_df3`, lowered (5,350 to 4,800 and 1,240 to 100).
**Changed, not in the patch:** `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one section at EOF; take it from the branch).
Upstream Ruffle corpus `8ac301c9348f11229d988b301eec4727d758e2fe`. Base of the A/B: `2ef4a2be`; the branch then merges master `7201a51d`.

**Grading: `images=true`, `categories=full`** (AVM2 `draw()` changes), graphics and no-graphics (`avm2_cpu_raster.c` runs in both). The recompiler does not change.

## For the maintainer and the coordinator first

1. **Flash's HIGH quality is its LOW rasteriser on a grid 4 times finer, averaged over 4 x 4.** This reopens the register's "Flash-exact HIGH coverage" NO-GO.
   Rendering a HIGH row through our own LOW code in a 4x viewport and averaging, with no code change, gives `lines_in_open_fill` **exactly** (385 channels to 0)
   and takes `acid-scale` from 45 to **0** over its tolerance. Details under "Lead 1".
2. **`draw()` at LOW is not anti-aliased in Flash.** The 2026-09-29 ruling was "match Flash"; its evidence, the golden of `acid-bitmap-draw_quality_low`, turns out to be a HIGH recording.
   With this patch we equal FP32's LOW picture of that test exactly, but the row **fails until its golden is swapped** (candidate 1 below). Land the two together.

## Verdicts

| group | verdict | pixel rows that flip |
|---|---|---|
| A. `draw()` at LOW uses the LOW rasteriser | **GO** | `avm2/bitmapdata_opaque`, `avm2/blend_scroll` to PASS; `acid-bitmap-draw_quality_low` to fail without its swap |
| B. LOW text outlines round from their pen | **GO** | `visual/simple_shapes/text_field_mask` to PASS |
| C. SWF 5 rounds a half px up at LOW | **GO** | `from_gnash/misc-ming.all/place_object_test` to PASS |
| D. A stroke's records end at a new style table | **GO** | `from_shumway/gradientTransform` to PASS |
| E. `scrollRect` inside a mask does nothing | **GO** | `visual/simple_shapes/scroll_rect_mask` to PASS after its swap |
| F. HIGH coverage: `lines_in_open_fill`, `acid-scale`, `graphics_draw_triangles`, `avm2_button`, `bitmapbuttons`, `Video-EmbedSquareTest` | **HOLD**, mechanism now known (Lead 1) | 0 |
| G. `avm1_color` | **NO-GO** (s31: needs a surface for each cached clip) | 0 |
| H. `flash_text_TextField` | **NO-GO** (device-font family in the register) | 0 |
| I. Rows whose golden is Ruffle's or unknown | not chased | swaps and capture requests below |

**Priced: 5 pixel rows fail to pass now, 2 more by golden swaps alone, 1 pass to fail that its swap cures.** Trace: no row changes.

## 1. Is each golden Flash?

"Ours" is after the patch: channels that differ at all. LNX / WIN = FP32 captures at the quality we grade at.

| row | golden | quality of golden / graded | our distance to Flash |
|---|---|---|---|
| `avm2/bitmapdata_opaque` | Flash | LOW / LOW | **0** |
| `visual/video/colorconversion/h263` | Ruffle | LOW / LOW | Flash is up to 8 levels away everywhere; we are 3 channels from Ruffle |
| `from_shumway/bitmapbuttons` | Flash, within tolerance 4 | HIGH / HIGH | 39 over tolerance |
| `visual/fonts/duplicate_font` | Ruffle | LOW / LOW | 8,082 LNX and WIN (golden 8,070): Flash renders the text differently |
| `from_shumway/acid/acid-scale` | Flash, within tolerance 130 | HIGH / HIGH | 45 over tolerance |
| `visual/avm2_button_scroll_rect` | Ruffle | LOW / LOW | **0 LNX**, 6 WIN (golden 54) |
| `visual/text/String_path_variable_button` | Ruffle | LOW / LOW | 2,199 LNX, 1,769 WIN: a device font, the platforms differ |
| `visual/simple_shapes/text_field_mask` | Flash | LOW / LOW | **0** |
| `avm2/stage3d_bitmap` | Ruffle | LOW / LOW | the captures have no Stage3D picture, so none |
| `from_shumway/acid/acid-text-6` (2) | Ruffle or unknown | LOW / LOW | the captures are 327 and 13,110 from the golden; made with the old stub |
| `avm2/loader_events` | unknown | LOW / LOW | the LOW captures are blank (taken before the load) |
| `visual/cache_as_bitmap/avm1_color` | Flash | HIGH / HIGH | 230, one level each |
| `visual/cache_as_bitmap/edittext_scroll` (2) | Ruffle | LOW / LOW | 1,300 LNX, 1,012 WIN: a device font, the platforms differ |
| `visual/drawing_api/lines_in_open_fill` | Flash, LNX = WIN | HIGH / HIGH | 385 |
| `avm2/blend_scroll` | Flash | LOW / LOW | **0** |
| `from_gnash/misc-ming.all/place_object_test` | Flash (the "newstub" capture is exact) | LOW / LOW | **0** |
| `visual/simple_shapes/scroll_rect_mask` | Ruffle | LOW / LOW | **0 LNX**, 4 WIN (golden 11,612) |
| `from_shumway/acid/acid-text-escape` | Ruffle or unknown | LOW / LOW | the capture is 13,844 from the golden; old stub |
| `visual/cache_as_bitmap/avm2_button` | Flash (upstream corrected it against FP32) | HIGH / HIGH | 520 over tolerance |
| `from_shumway/acid/acid-text-x` | Ruffle or unknown | LOW / LOW | the capture is 21,534 from the golden; old stub |
| `from_shumway/gradientTransform` | Flash, LNX = WIN | LOW / LOW | **0 over its tolerance 3** (largest difference 2) |
| `from_gnash/misc-ming.all/Video-EmbedSquareTest` | Flash, all but 84 channels | HIGH / HIGH | 732 over tolerance |
| `from_shumway/flash_text_TextField` | probably Flash | LOW / LOW | golden and capture differ by up to 15 levels; we draw no text |
| `avm2/graphics_draw_triangles` | Flash, LNX = WIN | HIGH / HIGH | 978 over tolerance |

**The brief's title is off for most rows:** 17 of these 24 are graded at LOW.
Captures: `session27-fanout-reports/golden-provenance/`, `session28-fanout-reports/lowq-recapture/` and `lowq-corner-rule/flash_rest/`, `session31-fanout-reports/w3-local-oracles/`.

## 2. What was wrong

**A. `draw()` at LOW.** We anti-aliased every vector `draw()`. At LOW Flash uses the same scan as for the stage: path points to whole px, one sample.
- `render_webgpu.c`: `render_webgpu_lowq_draw_path` and `render_webgpu_lowq_draw_run` give the CPU raster the rectangles of the existing `lqs_*` scan. Without the 16 stage strips: with them `blend_scroll` has 6 wrong px.
- `avm2_cpu_raster.c`: `cpu_lowq_rects`, `CPU_PAINT`, `cpu_paint_over`. `avm2_display.c`: `avm2_graphics_cpu_composite` passes the raw paths (`gfx_lowq_stroke_style` is the stage's own code, moved).
- `avm2_bitmap.c`: `bd_draw`, and `bd_lowq_tsnap`, which moves each level of the drawn tree to a whole px as the stage does. `action.c`: the AVM1 `draw()`.
- An explicit `drawWithQuality` quality is honoured.
- A translucent draw now blends with Flash's integers, `src + ((dst * (256 - a)) >> 8)`, at every quality.
- Held-out check: `acid-bitmap-draw_quality_low` was not used for the rules, and is **0** channels from FP32 LOW (107,914 before).

**B. LOW text.** `tag.c` `tf_low_glyph_path`: the outline was rounded in stage px. A half px at an odd pen then went the wrong way. It now rounds relative to the pen, as static and AVM2 text already did.

**C. SWF 5.** `render_webgpu.c` `lqs_add`: an edge that crosses a row at exactly half a px goes to the even px, but up in a SWF 5 file. Over the 144 px left in `place_object_test`: up 0, even 144, down 280, odd 136.
Held-out check: the text of `shape_test`, the other SWF 5 row, is exact too. `morph_test1` (SWF 6, same line of text) needs "even". Whether the switch is at 5 or 6 is thus settled; why is not.

**D. `gradientTransform`.** `render_webgpu.c` `lqs_stroke`: a timeline stroke's record range also holds the style table that follows it, and the scan gave up on the whole stroke. It now stops there (240 px to 1).
The last px is a corner: a **mitred 1-px stroke leaves out the corner px of an inner join, but not of the closing one.** That rule rests on this one px. No other LOW row has a mitred 1-px stroke, so nothing else can confirm or contradict it (request 4).

**E. `scroll_rect_mask`.** `tag.c` `avm1_scroll_rect_for_entry`: a clip inside a `setMask` mask ignores its `scrollRect`, for its position and its crop.

## 3. Before and after, same box

Channels over the row's tolerance; md5 of every other headline picture is unchanged.

| row | before | after | status |
|---|---|---|---|
| `avm2/bitmapdata_opaque` | 4 | **0** | fail to PASS |
| `avm2/blend_scroll` | 391 | **0** | fail to PASS |
| `visual/simple_shapes/text_field_mask` | 124 | **0** | fail to PASS |
| `from_gnash/misc-ming.all/place_object_test` | 444 | **0** | fail to PASS |
| `from_shumway/gradientTransform` | 718 | **0** | fail to PASS |
| `visual/simple_shapes/scroll_rect_mask` | 468 | 11,612 (FP32 LNX: 11,368 to **0**) | fail, fail; PASS after its swap |
| `visual/avm2_button_scroll_rect` | 54 | 54 (FP32 LNX: 0) | fail, fail; PASS after its swap |
| h263, bitmapbuttons, duplicate_font, acid-scale, String_path_variable_button | 3, 39, 39, 45, 78 | same | fail |
| stage3d_bitmap, acid-text-6 (2), loader_events, avm1_color, edittext_scroll (2) | 177, 186 and 21, 188, 230, 287 and 289 | same | fail |
| lines_in_open_fill, acid-text-escape, avm2_button, acid-text-x | 385, 480, 520, 594 | same | fail |
| Video-EmbedSquareTest, flash_text_TextField, graphics_draw_triangles | 732, 966, 978 | same | fail |
| `from_shumway/acid/acid-bitmap-draw_quality_low` | 33,063 over 5 (limit 35,000) | 66,861 (FP32 LOW: **0**) | PASS to fail; PASS after its swap |

## 4. The gate

Every picture by md5, clean master against the patch, on `2ef4a2be`. The trace status is the same in every pair.

| set | tests | pictures | moved |
|---|---|---|---|
| headline rows | 24 | 26 | 6 |
| rows named for A to E and their neighbours | 32 | 26 | 4 |
| every other LOW row with a picture in the mirror | 232 | 349 | 3 |
| rows above LOW that call `draw()` | 43 | 21 | 2 |

The LOW rows come from `avm1`, `avm2`, `visual`, `from_shumway`, `from_gnash`, `fonts`, `text` and `regression` (33 rows).

| moved picture (not a headline row) | change | why | budget |
|---|---|---|---|
| `regression/lowq_glyph_probe_df3` | 1,200 to **84** ch from FP32 | B; **not used to find the rule** | 1,240 to **100** |
| `regression/lowq_glyph_probe_df2` | 5,181 to **4,767** ch from FP32 | B; not used either | 5,350 to **4,800** |
| `from_gnash/misc-ming.all/shape_test` | 4,617 to **4,583** px from FP32 | C; the text is now exact | fails both |
| `from_shumway/acid/acid-bitmap-draw_quality_low` | to **0** ch from FP32 LOW | A | fails until its swap |
| `from_shumway/acid/acid-bitmap-draw_quality_high` | 49,116 to **29,630** px from its Flash golden; over 5: 32,391 to 32,475 ch; over 32: 568 to 586 | blend formula of A | 35,000 and 700, passes both |
| `avm2/bitmapdata_draw` | 4,679 to **4,663** ch; over 16: 2,515 to 2,494 | blend formula of A | passes both |
| `avm2/bitmapdata_drawwithquality` (2) | over 16: 2,932 to 2,917 and 2,515 to 2,494 | blend formula of A | 3,200 and 3,204, passes both |
| `avm2/away3d_advanced_shallow_water_demo` | 816 px; over 30: 1,064,190 to 1,065,501 ch | A: its gradient sprites are drawn at LOW | fails both |

**No-graphics:** 12 rows that draw or are touched (`bitmapdata_opaque`, `blend_scroll`, `bitmapdata_drawwithquality`, `acid-bitmap-draw_quality_low`, `bitmapdata_draw`, `bitmapdata_draw_masks`, `bitmap_data`,
`avm2_bitmapdata_draw_filtered`, `gradientTransform`, `scroll_rect_mask`, `place_object_test`, `BitmapDataDraw`) all pass.

**After merging master `7201a51d`** the headline rows and 37 related ones (LOW probes, displacement, `draw()`) ran again on both trees: the same pictures moved by the same amounts, the trace status of all 61 rows is the same in both trees, and the numbers of section 3 are from this run.
Seven rows with blend modes or shaders, which can reach the CPU raster through `avm2_cpu_walk`, were added there: 14 pictures, none moved. `blend_scroll` and `scroll_rect_mask` pass again without graphics.

**Not run:** the standing render canary list as such, and HIGH rows that neither draw nor are named above. A and D compile only at LOW or run only inside `draw()`; B and C are LOW paths; E needs a `scrollRect` inside a mask.
Five rows are added to the canary list.

## EXPECTED-FLIP LEDGER

**Trace:** none.

**Pixel, fail to PASS:** `avm2/bitmapdata_opaque`, `avm2/blend_scroll`, `visual/simple_shapes/text_field_mask`, `from_gnash/misc-ming.all/place_object_test`, `from_shumway/gradientTransform`.

**Pixel, PASS to fail, unless candidate 1 lands with the patch:** `from_shumway/acid/acid-bitmap-draw_quality_low`.

**Pixel, fail to PASS by the swaps alone:** `visual/simple_shapes/scroll_rect_mask` (candidate 2), `visual/avm2_button_scroll_rect` (candidate 3).

**Move without a flip:** the rows of the second table in section 4 other than `acid-bitmap-draw_quality_low`. `lowq_glyph_probe_df2` and `lowq_glyph_probe_df3` must pass under their new, smaller budgets.

## flash_fixes candidates (I did not edit `fixes.json`)

All in `session28-fanout-reports/lowq-recapture/`:

| | row | capture | golden to capture | ours to capture |
|---|---|---|---|---|
| 1 | `from_shumway/acid/acid-bitmap-draw_quality_low` | `provenance-audit/png/from_shumway__acid__acid-bitmap-draw_quality_low__output.low.png`; LNX = WIN (session 27) | 30,511 px | **0** |
| 2 | `visual/simple_shapes/scroll_rect_mask` | `png/visual__simple_shapes__scroll_rect_mask__output.low.png` | 11,612 ch | **0** (WIN 4) |
| 3 | `visual/avm2_button_scroll_rect` | `png/visual__avm2_button_scroll_rect__output.low.png` | 54 ch | **0** (WIN 6) |

For 1 the checks of `test.toml` (35,000 over 5) could become tolerance 0. For 2 and 3 Linux and Windows differ by 2 px each, so the maintainer picks the platform.

## New unclaimed leads

**Lead 1. HIGH = the LOW rasteriser at 4x, averaged.** What supports it:
- A plain diagonal in `graphics_draw_triangles` is 159 above and 95 below: 10 and 6 of 16 sub-pixels, what a whole-px staircase on the 4x grid gives. Exact area would give 8 of 16.
- Rows graded at LOW in a viewport 4 times larger, then `floor(sum / 16)`. Channels over tolerance:

| HIGH row (golden = Flash) | now | 4x LOW, averaged |
|---|---|---|
| `lines_in_open_fill` | 385 | **0, exact** |
| `acid-scale` | 45 | **0** |
| `graphics_draw_triangles` | 978 | 181, all one step of 16 |
| `avm1_color` | 230 | 904 cut, 8 rounded; one level each |
| `bitmapbuttons` | 39 | 728 |
| `avm2_button` | 520 | 1,067 |
| `Video-EmbedSquareTest` | 732 | 1,815 |

- The last three get worse in this crude test. They hold bitmaps, text or cached surfaces, which it also samples at 4x; that is probably the cause, but I did not check it.
- `Video-EmbedSquareTest`'s line of text, worked out offline with the LOW glyph rules at 4x: every straight-sided letter is exact (`-`, `x`, `t`, and `r` with its curves). 39 of its px are one or two steps off, all at the flat tops of round letters.
  There the edges have 16.16 slopes cut toward zero and ties go up, not to the even px. Which curves are drawn as one straight line follows the LOW rule in every case I could tell.
- **Completion mechanism:** for each shape at HIGH, run `lqs_*` on the 4x grid on the CPU, count the 16 sub-pixels, and draw runs of equal coverage with `renderer_draw_cov_runs`, which rotated text already uses (`tag.c` `tf_cpu_cov_fill`).
  Neighbouring fills of one shape need a decision about shared edges. It moves nearly every HIGH picture, Ruffle's goldens included, so it needs a slot of its own and a full image run. I shipped none of it.

**Lead 2. `from_gnash/misc-ming.all/shape_test`** (golden = Flash) has only one thing left: a self-touching path whose fill Flash spills to the right, 4,583 px. It looks like a real Flash bug in the winding of coincident edges.

**Lead 3. LOW text from SWF 5** is the only place where I found the SWF version in the rasteriser. Whether SWF 5 shapes, not only text, round up is not covered by a row.

## Refuted

- *"Flash anti-aliases `draw()` at any stage quality"* (policy entry of session 22): see A.
- *"`place_object_test` and `shape_test` are not FP32 goldens"* (session 30): the session 27 captures with the new stub equal both exactly; the older captures were not at LOW.
- *`place_object_test`'s misses come from strips of the redrawn area:* no curve in that text is long enough to meet a strip; sweeping the strip height changes no px.
- *"Exact horizontal coverage on four sub-rows"* as the HIGH rule (`tag.c`, above `tf_cpu_cov_fill`): the plain diagonals above contradict it. It was fitted on rotated text, and is close there.
- *`flash_text_TextField` as a small miss:* we draw no text at all there. The font is missing, as in Ruffle's runner, whose trace we also match.

## Held, with what would finish them

- **HIGH rows of group F:** Lead 1.
- **`avm1_color`:** a surface for each cached clip, cut to 8 bits before it is composited (session 31).
- **`flash_text_TextField`:** the device-font metrics family in `NO_GO_REGISTER.md`.
- **`h263`, `duplicate_font`, `String_path_variable_button`, `edittext_scroll`:** Ruffle goldens, and our picture is not Flash's either. Nothing to do until a platform is chosen for device text.
- **`acid-text-6`, `acid-text-escape`, `acid-text-x`, `loader_events`, `stage3d_bitmap`:** the captures below.

## LOCAL ORACLE REQUESTS

1. FLASH: `from_shumway/acid/acid-text-6` (frame 5 and last), `acid-text-escape`, `acid-text-x`, image, direct, **LOW with the new stub**. Compare with `output.expected.png`: is the golden Flash?
2. FLASH: `avm2/loader_events`, image, direct, LOW, taken **after** the loads have finished. Compare the 100 x 100 px at the top left.
3. FLASH: `avm2/stage3d_bitmap`, image, screen, LOW, on a machine where Stage3D renders. Compare with the golden.
4. FLASH: a new SWF with 1-px mitred strokes (LINESTYLE2, solid), four closed rectangles started at each corner, both directions, image, LOW. Which corner px are missing?
5. FLASH: `visual/simple_shapes/scroll_rect_mask` with (a) the `scrollRect` on the mask clip itself and (b) a timeline mask in place of `setMask`, image, LOW. Does the `scrollRect` count?
6. FLASH: `from_gnash/misc-ming.all/shape_test` with its SWF version byte set to 6, image, LOW. Do the ties in the text change to those of `morph_test1`?
