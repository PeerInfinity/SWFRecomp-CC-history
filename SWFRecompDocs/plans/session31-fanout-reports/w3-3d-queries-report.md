# w3-3d-queries: queries and paint of objects with a 3D property

Base: origin/master `6f5746cb`, which holds `w3-avm2-3d-strokes` (`06a6f0c4`).

**New files:** `ruffle-tests/tests/swfs/regression/{avm2_turned_query,avm2_turned_paint,avm2_hole_ties,avm2_curve_split}/` (captures as goldens);
`w3-3d-queries-oracle/{turned_container,cubic_split}/Test.as`, `README.md` beside this report.

**Land:** `git apply w3-3d-queries.patch` (a `--binary` diff). Docs outside the patch, on this branch: `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`,
`ruffle-tests/tests/swfs/regression/README.md`. Grade with `images=true`, `categories=full`.

## Result

| Test | Before | After |
|---|---|---|
| `regression/avm2_turned_query` (trace) | output_mismatch, 29 of 86 lines off | pass |
| `regression/avm2_hole_ties` (trace) | output_mismatch, 66 of 85 lines off | pass |
| `regression/avm2_turned_paint` (image) | fail: 56,012 channels over 16, 31,294 over 64 | pass at our budget: 6,125 and 262 |
| `regression/avm2_curve_split` (image) | pass at our budget: 6,004 over 64, nearly all the cubic | same picture |
| `avm2/displayobject_z` (image, Flash golden, not used for the fit) | pass at upstream's wide budget: 17,243 over 10, 6,407 over 100 | 246 and 20 |
| `avm2/geom_transform` (image) | pass: 3,428 outliers | pass: 0 outliers |
| `regression/avm2_rotation3d` | pass | pass, same trace |

## What Flash does, and what we now do

1. **Queries** (`avm2_display.c` `m3d_bounds`, `xf3_*`). All 86 lines of `turned_query` match.
   - Bounds: corners in perspective, to 1/4 px, then the whole stage pixels they touch. In another space: that box's corners go back through its matrix, to the
     nearest twip. A flat object inside a turned one: each corner to a whole pixel.
   - `localToGlobal`: 1/4 px, then a whole pixel, a half to the even one. `globalToLocal`: the nearest twip.
   - `pixelBounds`: the matrix of every object with a 3D property counts as the identity.
   - `hitTestPoint` on an object inside a turned one: never a shape, and a box only if the object is turned itself.
   - `pixelDissolve` over 16 px: matched already; nothing changed.
2. **Paint** (`avm2_w3_grow`, `avm2_w3_project`, `render_webgpu_draw_bitmap_quad_turned`). The half pixel has a cause: Flash paints the object flat into a
   bitmap with two transparent pixels round it and stretches that over the quad, from the centre of the first pixel to the centre of the last, with a bilinear filter. A
   simulation of that rule is within 0.4/255 rms of the picture in seven cells and 0.8 in the `Bitmap` cell (ours was 12 to 76). The coordinator's (0.25, 0.5) and "none" for two
   shapes are this rule too, not exceptions. We place geometry by the same rule but draw it directly: the outline is right, edges inside a shape stay sharper than Flash's.
   A `Bitmap` with its own 3D property is filtered exactly so. `z` alone takes this path too (Flash does the same), which is what repairs `avm2/displayobject_z`.
3. **`hole_ties`**: all 84 lines. The rule is not about the tips: `hitTestPoint(x, y, true)` tests a thick closed outline at a whole pixel, a half going to the even one.
   **This changes flat objects** with such an outline when a script asks at a fraction of a pixel, which the assignment otherwise excludes; the capture is of flat objects.
   I first applied it to every shape, and `avm2/displayobject_globaltolocal` (a fill asked at 100.5) went to fail, so fills keep the exact point. No other row moved.
   To leave it out, drop `g_pick_whole_px` and the fixture.
4. **`curve_split`**: 11 of 12 cells match with no change (edges aside), so a quadratic is cut from 95 degrees or less, and not at 90. The twelfth, a cubic, does not: Flash's
   hole has one long curve on each side where ours has two chords, so Flash uses fewer quadratics (two would fit). One size is not enough to tell the rule. Left as is.

## Left out

- The softness inside a turned shape. Mechanism: paint the object into an offscreen layer at 1 texel per pixel and draw it with `render_webgpu_draw_bitmap_quad_turned`'s mapping. Residue
  on `avm2_turned_paint`: 6,125 channels over 16, 262 over 64.
- The cubic (above); `cubic_split` is requested.
- `mouseX` / `mouseY`, filters, masks and `BitmapData.draw` of turned objects: still flat, not captured.
- AVM1 `hitTest(x, y, true)` may round to whole pixels as well. Not captured, not changed.
- UNVERIFIED choices: a turned container asked by `hitTestPoint` finds its flat children where they are drawn; mouse picking uses the drawn place; `hitTestObject` uses the new boxes; an
  object behind the eye has no box. `turned_container` asks about all but mouse picking.

## EXPECTED-FLIP LEDGER

**Trace, new passes:** `regression/avm2_turned_query`, `regression/avm2_hole_ties` (new rows). No existing trace row changes.
**Pixel, new passes:** `regression/avm2_turned_paint`, `regression/avm2_curve_split` (new rows).
**Pixel, moving towards Flash, pass before and after:** `avm2/displayobject_z`, `avm2/geom_transform`.
**No pass-to-fail, and nothing moves away from Flash.** No image without a 3D property moves.

## Checks

- **Before/after on 274 rows**: every row whose SWF names `hitTestPoint`, `hitTestObject`, `pixelBounds`, a 3D property, a `Matrix3D` or a perspective, or may set `z`; the mouse and
  button rows; the regression rows of the previous slice; the fixtures of `w3-minified-bitmaps`. 268 were byte-identical; five others are in the table; the sixth was the
  regression described under 3, since fixed. The 95 rows with hit tests, picking or 3D ran again on the final code: 90 identical, the same five moved.
  This was against `250ef9a6` plus the previous slice. After merging `c837f7c8` I ran 20 of them once more, with the same result; the last merge touches no AVM2 or renderer file.
- `from_shumway/avm1movie` mismatches before and after alike.
- No-graphics: `avm2_turned_query`, `avm2_hole_ties`, `avm2_rotation3d`, `avm2/displayobject_globaltolocal`, `avm2/displayobject_z` pass.
- Address sanitizer (leak check off): clean on `avm2_turned_query`, `avm2_hole_ties`, `avm2_turned_paint` and both new probes. The `avm2_turned_paint` run and the `turned_container`
  one came before the fix under 3, which they do not reach with a stroke outline.
- The rest of the render canary list was not run.

- **Browser:** same runtime files, nothing to mirror. Not run in a browser. The quad scales with the stage; Flash's bitmap resolution at other stage scales is not captured.
- Files touched: `avm2_display.c`, `render_webgpu.c` / `.h`, `renderer.h`, `render_stub.c`. In `render_webgpu.c` only `render_webgpu_draw_bitmap_quad_scaled` (three small spots behind
  `g_quad_turned`, which is 0 for everything flat) and the new `_turned` function: no change to the 2D sampler that `w3-bitmap-objects` is working on. `action.c` and `tag.c`: untouched.

## New unclaimed leads

- AVM1 `hitTest` rounding (above).
- Flash caches a turned object as a bitmap, so its strokes and text are rasterised flat first; text on a turned field is drawn by us at the nearest 2D matrix.

## LOCAL ORACLE REQUESTS

`w3-3d-queries-oracle/README.md`: `turned_container` (trace) and `cubic_split` (picture).
