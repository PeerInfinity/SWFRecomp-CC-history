**Pushed to `fanout/w3-high-residues`, the only branch this session may push to.** No `fanout/w3-bitmap-objects` branch exists.

# s31 w3-bitmap-objects: one Flash bitmap sampler for fills, enlarged fills and Bitmap objects

`w3-bitmap-objects.patch` is on `da347084`, on top of the landed `250ef9a6`. Upstream Ruffle corpus `a2040c9aea45a91f73cfef708bf5f8a9b74446a4`.

New files:
- `SWFRecompDocs/plans/session31-fanout-reports/w3-bitmap-objects-report.md` (this file), `w3-bitmap-objects.patch`
- `SWFRecompDocs/plans/session31-fanout-reports/w3-bitmap-objects-probe/{attach_probe.py,attach_probe.swf}` (AVM1, needs captures; see the end)
- `ruffle-tests/tests/swfs/regression/avm2_bitmap_objects_high/{Test.as,test.swf,test.toml,output.txt,output.expected.png}`
- `ruffle-tests/tests/swfs/regression/avm2_bitmap_objects_low/{test.swf,test.toml,output.txt,output.expected.png}`

## Verdict

**GO for AVM2 `Bitmap` objects and for enlarged fills.** Your probe is exact at LOW (131,372 wrong channels before, 0 after). At HIGH the
channels more than 3 levels off go from 46,534 to 1,121, and none is more than 64 off. `from_gnash/misc-ming.all/BeginBitmapFill` goes from
fail to pass; the rule was not fitted on it. No comparison goes from pass to fail, and no trace status changes.
**AVM1 `attachBitmap` is unchanged**: no corpus row can decide it (below).

## What changed

- **Bitmap objects** (`render_webgpu_draw_bitmap_object`): LOW is always the nearest texel. HIGH honours `smoothing`. A shrunk one reads a mip level.
- **Enlarged fills at LOW** never smooth.
- **Ties: the rule landed in `250ef9a6` was wrong.** It floored each step to 16.16. The enlarged cells disprove that. Flash rounds the
  full-size step to 16.16, then divides it by 2^level and truncates. The rounded step multiplies the pixel position, the exact one the origin.
  On a CPU model this fits every new cell and the older captures except 3 pixels of one LOW `acid-bitmap-fill` panel.
- **One fitted constant without an explanation:** HIGH needs an offset of 1.5/65536 texel to settle the ties of a single cell
  (type 0x42 at .45 px). 1.13 to 1.87 all work.
- **Slanted edges of bitmap fills at LOW** now follow the same edge rule as solid fills, which bitmap fills were excluded from. This is what
  fixes `BeginBitmapFill` (105 to 45 channels over 50, budget 100) and the circle in `avm2_minified_bitmap_low` (486 to 138). Bitmap quads stay excluded.
- **3D objects are untouched.** A turned `Bitmap` keeps the path of `da347084`, filtering at LOW included; no LOW capture of one exists.
  A bitmap fill on a turned object keeps the plain samplers.

A first version also rounded the matrix itself. It fitted all the probe cells but broke `acid-color` frame1, which is exact against FP32.
That version is gone, and `acid-color` is at 0 again.

## Cost per Bitmap draw

From reading the code; **not timed**, and not run in a browser.

| draw | before | after |
|---|---|---|
| 1:1, unsmoothed | upload, 1 texel read | the same, plus a few CPU float operations |
| 1:1 on whole pixels, smoothed | the same as unsmoothed | the same as unsmoothed |
| enlarged, unsmoothed | upload, 1 read | the same |
| anything at LOW, not shrunk | upload, 1 read | the same |
| enlarged, smoothed, HIGH | nearest, 1 read | one hardware-filtered read |
| 1:1 at a fractional offset, smoothed, HIGH | nearest, 1 read | 4 reads, integer path |
| shrunk less than 2x | upload, 1 read | no mips; 1 read, or 4 when smoothed at HIGH |
| **shrunk 2x or more, even size** | upload, 1 read | **a CPU mip pass and up to 1/3 more upload on each draw**; 1 read, or 4 when smoothed at HIGH |

The usual blitting draw (1:1 or enlarged, unsmoothed) gets no mips, no extra upload and no slower shader path. **An unsmoothed
axis-aligned draw shrunk 2x or more does pay for mips**, because Flash reads a mip level there. That departs from the letter of your condition.
If a game suffers, skip `bitmap_mips_needed` in `render_webgpu_draw_bitmap_object`; the cells at 50 % and below then go wrong.

## Before and after

Clean `da347084` against the patch, same machine, -O0. "tN" = channels more than N levels off, with the budget in brackets.

| comparison | before | after |
|---|---|---|
| `regression/avm2_bitmap_objects_low` (new) | FAIL t0 (0) 131,372 | pass 0 |
| `regression/avm2_bitmap_objects_high` (new) | FAIL t3 (1121) 46,534, t64 (0) 10,061 | pass 1,121, 0 |
| `from_gnash/misc-ming.all/BeginBitmapFill` | FAIL t50 (100) 336 | **pass 45** |
| `from_shumway/acid/acid-image` | FAIL t11 (9) 461 | FAIL 277 |
| `regression/lowq_sample_point_probe` | pass t2 (2000) 1,111 | pass 880 |
| `regression/avm2_minified_bitmap_low` | t0 486 | 138 (budget tightened 486 to 138) |
| `regression/avm{1,2}_minified_bitmap_timeline_high` | t1 392 | 303 (budget tightened 392 to 303) |
| `from_shumway/acid/acid-blend-2` output.40 | pass t20 (9000) 1,598 | pass 1,588 |
| `from_shumway/acid/acid-bitmap-fill` | pass t2 (54) 54 | pass 54; summed error 208,087 to 207,356 |
| `regression/avm2_minified_bitmap_high` | pass t2 (855) 855 | pass 855; summed error 107,054 to 105,276 |

**Rows that move away from Flash**, by summed error; none by a graded count:
- `avm2/graphics_bitmaps`: 15,786 to 15,949. 99 pixels move, each by 1 level. No FP32 capture of it was found, so this is against the golden only.
- `regression/avm2_bitmap_paint_snap`: 2,277 to 2,857, still 0 channels more than 1 off.
- `regression/avm{1,2}_minified_bitmap_timeline_high`: 63,349 to 65,327, with fewer channels more than 1 off.

## Checks

- 546 tests (every bitmap, fill and `Bitmap` row I could list, all HIGH comparisons, the canary) on the patch and on master as of `06a6f0c4`:
  718 of 732 rows identical; the other 14 are the ones named above plus `avm2/displayobject_z`, which no longer moves.
- Master then moved to `da347084`. After merging, 33 tests (all movers and master's new fixtures) against that base, and the 253 canary and headline
  tests against the earlier patched run: 296 of 296 rows identical. **The full 546 were not repeated after that merge.**
- `SWF_BITMAP_MIP=0` fails both new fixtures. -O2 gives the same bytes on three fixtures. No-graphics traces pass on five tests. These three were run before that merge.
- `apply_flash_fixes.py --check` passes and the upstream reports regenerate unchanged. No new `flash_fixes` candidate.

## EXPECTED-FLIP LEDGER

- **Pixels, fail to pass:** `from_gnash/misc-ming.all/BeginBitmapFill`.
- **Pixels, new and passing:** `regression/avm2_bitmap_objects_high`, `regression/avm2_bitmap_objects_low`.
- **Pixels, pass to fail:** none.
- **Pixels, still failing with a new count:** `from_shumway/acid/acid-image` (277).
- **Trace:** no flips; two new rows, the fixtures above.
- Grade with `images=true`, `categories=full`, plus the no-graphics leg (`render_stub.c` gained one stub).

## Left over

- **Left column and top row of a shrunk, smoothed Bitmap at HIGH.** Flash averages about four samples there; we take one. Fills and enlarged
  Bitmaps are not affected. It is most of the 1,121 budget. Next step: fit the edge weights (measured for a bilinear fraction of
  .167, .5 and .833: .375, .625, and .125/.75/.125).
- **`acid-image`:** 277 channels over a budget of 9; cause not found in this slice.
- **Video:** left alone, as you asked.
- **Browser:** it compiles the same `render_webgpu.c`, so nothing needs mirroring. Not run there.

## LOCAL ORACLE REQUESTS

**`w3-bitmap-objects-probe/attach_probe.swf`**: FP32 Linux, one capture at HIGH and one at LOW, 550 x 400, after it traces "done".
24 AVM1 `attachBitmap` cells: smoothed and unsmoothed, 20 % to 300 %, whole and fractional offsets, and rotated by 30 degrees
(layout in the header of `attach_probe.py`).

Why: 31 corpus tests call `attachBitmap` and 15 have an image. Sending all 15 through the unsmoothed sampler changed no pixel, so they cannot confirm the
rule or refute it. If the captures match the AVM2 rule, the change is the one call in `SWFModernRuntime/src/libswf/tag.c` that draws an attached
bitmap, plus storing the smoothing argument.
