**Pushed to `fanout/w3-high-residues`, the only branch this session may push to.** No `fanout/w3-attach-bitmap` branch exists.

# s31 w3-attach-bitmap: AVM1 attachBitmap samples like an AVM2 Bitmap

`w3-attach-bitmap.patch` is on `963ffaea` (your landed `19bf231e` and `25c40b65` included). Upstream Ruffle corpus `a2040c9aea45a91f73cfef708bf5f8a9b74446a4`.

New files:
- `SWFRecompDocs/plans/session31-fanout-reports/w3-attach-bitmap-report.md` (this file), `w3-attach-bitmap.patch`
- `ruffle-tests/tests/swfs/regression/avm1_attach_bitmap_high/{make_swf.py,test.swf,test.toml,output.txt,output.expected.png}`
- `ruffle-tests/tests/swfs/regression/avm1_attach_bitmap_low/{test.swf,test.toml,output.txt,output.expected.png}`

## Verdict

**GO.** At LOW all 20 axis-aligned cells and the inside of the four turned ones match FP32 exactly: 42,035 wrong channels before, 306 after, all on the
outline of the turned clips. At HIGH, channels more than 3 levels off go from 178,908 to 4,390. No existing comparison changes.

**It took more than the one call.** Your model found the sampler; three other differences showed up in the captures:

1. **Origin.** Flash snaps a dynamic clip's origin to whole pixels at LOW and 1/4 px at HIGH, like any placed object. We did not snap dynamic clips.
2. **Edges at HIGH.** Flash does **not** antialias an `attachBitmap`'s edges, though it does an AVM2 `Bitmap`'s. A pixel is painted whole when its
   centre is inside the area, edges included, with the area on the 1/4-px grid. So AVM1 does not follow the AVM2 rule there.
3. **Turned bitmaps.** At a scale of 1 or more they missed the sample shift that shrunk ones already had. This also applies to turned AVM2 Bitmaps.

## What changed

- `action.c`, `action.h`: `attachBitmap` stores its 4th argument as a Boolean.
- `tag.c` `attached_bitmap_render_cb`: the one call. `apply_dynamic_mc_transforms`: the origin snap.
- `render_webgpu.c` `render_webgpu_draw_bitmap_object`: hard edges at HIGH (AVM1 only) and the integer path for turned bitmaps. At LOW, the outline of a turned
  bitmap follows the edge rule bitmap fills have (618 to 306 channels in the fixture).

**Left as they were, on purpose:**
- Images loaded with `loadMovie` share the callback but keep the old quad. No capture says how Flash samples them.
- The snap skips a clip that also has a drawing, and a clip inside a filter or `cacheAsBitmap` layer. For nested dynamic clips it snaps the composed
  position once, not level by level. The probe has no nested clip.
- A 1:1 `attachBitmap` at a fractional position keeps antialiased edges at HIGH: not captured.

## Browser

**No second edit is needed.** `tag.c` has two frame loops, one for the offscreen build and one for the browser. Both call
`apply_dynamic_mc_transforms` and pass the same `attached_bitmap_render_cb`, which sits outside the split. `render_webgpu.c` is shared; the browser
gets its HIGH half. Both fixtures give the same bytes with `SWF_BROWSER_ARMS_TU=action.c`. **Not run in a real browser.**

## Before and after

Clean `b204cc4d` against the patch, same machine, -O0. "tN" = channels more than N levels off, with the budget in brackets.

| comparison | before | after |
|---|---|---|
| `regression/avm1_attach_bitmap_low` (new) | FAIL t0 (306) 42,035 | pass 306 |
| `regression/avm1_attach_bitmap_high` (new) | FAIL t3 (4390) 178,908, t64 (1269) 29,984 | pass 4,390, 1,269 |

**Rows that move away from Flash: none.** No other row moves at all, the 15 `attachBitmap` tests with an image included. So the captures
are the only evidence for AVM1, and **no corpus row tests the turned-bitmap change on AVM2**; it is inferred from the AVM1 cells.

## Cost

By reading the code; not timed.
- **AVM2, not turned:** unchanged from `19bf231e`.
- **AVM2, turned:** the integer path instead of the plain sampler. 1 read as before, or 4 when smoothed at HIGH and not enlarged. Mips only when shrunk 2x or more.
- **AVM1 at 1:1, unsmoothed:** unchanged. **AVM1 scaled, unsmoothed:** the integer path, 1 read, because the plain sampler lost exact ties at x1.5.
- **AVM1 shrunk 2x or more:** a CPU mip pass and up to 1/3 more upload on each draw, as for AVM2.

## Checks

- 576 tests on the earlier base `4ad88dc0`: no pass to fail. (`avm2/geom_transform` moved in that run only because the stored base outputs predate `da347084`.)
- After merging the LOW rasteriser: 302 tests (all `attachBitmap` tests, the bitmap rows, headline and recent canary tests), master `b204cc4d` against the patch:
  316 of 318 rows identical, the other two are the new fixtures. **The full 576 were not repeated on that base.**
- After merging `963ffaea`: 22 tests, no change.
- `SWF_BITMAP_MIP=0` fails both fixtures. -O2 gives the same bytes. No-graphics traces pass on five tests. `apply_flash_fixes.py --check` passes.

## EXPECTED-FLIP LEDGER

- **Pixels, new and passing:** `regression/avm1_attach_bitmap_high`, `regression/avm1_attach_bitmap_low`.
- **Pixels, fail to pass / pass to fail:** none. No existing count should change.
- **Trace:** no flips; two new rows, the fixtures above.
- Grade with `images=true`, `categories=full`, plus the no-graphics leg (`action.c` and `render_stub.c` changed).

## Left over

- **HIGH, 4,390 channels over 3 levels:** the outline of the turned clips (Flash's edges look unantialiased there too; ours are antialiased), the first column and row
  of shrunk smoothed bitmaps (the same residue as AVM2), and black edge pixels. Where an unsmoothed bitmap's edge falls exactly on a pixel
  centre, Flash reads past the bitmap and paints black; we repeat the last texel.
- **LOW, 306 channels:** the outline of the turned clips.
- No new `flash_fixes` candidate.

## LOCAL ORACLE REQUESTS

None needed to land this. If you want to close the gaps above: a `loadMovie` image at 40 % and 150 %, a 1:1 `attachBitmap` at x.4, and a turned AVM2 `Bitmap`, at HIGH and LOW.
