# w2-avm2-display: AVM2 BitmapData, Graphics bounds and picking

Base: SWFRecomp-CC master `a9b5c1748`, merged into the branch (it holds the interim 2 patches).
The later `878a06fc` (recompiler, root Remove + Place) is merged too, without conflict; the nine
headline and fixture rows were re-run on it with the same results, the canary was not. Upstream Ruffle: `05ed8059a` (avm1, avm2, from_shumway, visual), `04e79de2a`
(fonts, text, from_gnash). **Grade with `categories=full`** (AVM2 runtime change). No recompiler change, no
no-graphics-only code.

**New files**
- `SWFModernRuntime/include/perlin_noise.h` (header only, on the include path of every build; no source list to edit)
- `ruffle-tests/tests/swfs/regression/avm2_bitmap_points/` (`Test.as`, `test.swf`, `output.txt`, `test.toml`, `split_probe.py`)
- `ruffle-tests/tests/swfs/regression/avm2_draw_triangles_bounds/` (`Test.as`, `test.swf`, `output.txt`, `test.toml`)
- `ruffle-tests/tests/swfs/regression/avm2_thick_stroke_hit/` (`Test.as`, `test.swf`, `output.txt`, `test.toml`)
- `SWFRecompDocs/plans/session31-fanout-reports/w2-avm2-display-oracle/` (sources for the oracle requests; not in the patch)

Also edited: `ruffle-tests/render_canary_tests.txt` (two members, in the patch), and, **outside the patch but on the
branch**, `ruffle-tests/tests/swfs/regression/README.md` (three rows) and
`ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at the end). The patch is a `--binary` diff, so
`git apply` also creates the three `test.swf` files.

## Verdicts

| Item | Verdict | Flips |
|---|---|---|
| 1 `drawTriangles` bounds | GO, all 8 captured lines | fixture |
| 2 invalid `destPoint` / `sourceRect` | GO, all 48 captured lines | fixture |
| 3 `perlinNoise` | GO, 8 of 8 dumps exact | fixture |
| 4 filter `strength` | GO, 7 of 7 lines | fixture |
| 5 thick closed strokes | GO, 100 of 100 lines, with one **fitted** constant (below) | `avm2/graphics_draw_graphics_data` |
| 6 `rotationZ` | GO | `avm2/displayobject_rotation_z` |
| 6 `getobjectsunderpoint` | GO | `from_shumway/getobjectsunderpoint` |
| 6 `bounds_mode` | GO on thin evidence (below) | `avm2/bounds_mode` |
| 6 `acid-shapes-testing` | GO on the trace axis; its image still fails | `from_shumway/acid/acid-shapes-testing` |
| 6 `simplebutton_childevents_script_order` | **NO-GO**, no rule | none |
| 7 `Sprite.hitArea` picking | GO, **unverified** (documented rule, no capture can click) | none |

No priced losses: no test was found to get worse.

## Before and after

Both legs on the same box, `--mode=graphics --recompile`, on the merged tree and on clean `a9b5c1748`. "Lines" is the
number of differing lines against `output.txt` (both sides of the diff counted).

| Test | Before | Lines | After | Lines |
|---|---|---|---|---|
| `avm2/displayobject_rotation_z` | ruffle_matched | 12 | pass | 0 |
| `avm2/graphics_draw_graphics_data` | ruffle_matched | 12 | pass | 0 |
| `avm2/bounds_mode` | ruffle_matched | 12 | pass | 0 |
| `avm2/simplebutton_childevents_script_order` | ruffle_matched | 2 | ruffle_matched | 2 |
| `from_shumway/getobjectsunderpoint` | ruffle_matched | 10 | pass | 0 |
| `from_shumway/acid/acid-shapes-testing` | ruffle_matched; image fail, 9183 outliers | 24 | pass; image fail, 9183 outliers | 0 |
| `regression/avm2_bitmap_points` | mismatch | 62 | pass | 0 |
| `regression/avm2_draw_triangles_bounds` | mismatch | 4 | pass | 0 |
| `regression/avm2_thick_stroke_hit` | mismatch | 40 | pass | 0 |
| `avm1/bitmap_data_perlinnoise` | pass; image pass, 0 outliers | 0 | pass; image pass, 0 outliers | 0 |
| `avm1/bitmap_data_thorough/perlinNoise` | pass | 3 | pass | 3 |

## Expected-flip ledger

Trace axis, `ruffle_matched` to pass (5):
- `avm2/displayobject_rotation_z`
- `avm2/graphics_draw_graphics_data`
- `avm2/bounds_mode`
- `from_shumway/getobjectsunderpoint`
- `from_shumway/acid/acid-shapes-testing` (its pixel axis stays failing, same outlier count)

New passing `regression` rows (3): `avm2_bitmap_points`, `avm2_draw_triangles_bounds`, `avm2_thick_stroke_hit`.

Pixel axis: no flip expected. Two passing images move, both closer to the expected one:
`avm2/displayobject_getbounds_shape` and `from_shumway/acid/acid-shapes`. Any other movement on either axis is not
predicted by this patch.

## Checks

- **Neighbour gate**: 246 tests in `--mode=graphics` (AVM2 BitmapData, filters, graphics, hit tests, picking, transforms;
  AVM1 `bitmap_data_thorough/*` and perlin; `from_shumway/acid/*`; drawing visuals; near `regression/avm2_*`), run on
  the patch over `dcdf7534c`. No trace regression. Two rows do not pass, both unchanged from the baseline:
  `avm1/bitmap_data_thorough/pixelDissolve` and `avm2/simplebutton_childevents_script_order`. The pixel failures are all
  on baseline-failing rows.
- **Render canary, full set** (210 tests, 276 images), clean against patch, both on `5e78b6b34`: 274 identical, 2 differ,
  no status change but the two new fixtures (fail to pass). Both moved renders are drawings a test makes from its own
  `getBounds`, moved by the `curveTo` rounding; both still pass and both are **closer** to the expected image (sum of
  channel differences): `avm2/displayobject_getbounds_shape` 347,823 to 311,573, `from_shumway/acid/acid-shapes`
  2,646,980 to 2,341,350. That second one is independent support for the rounding.
- **Render canary, 54-test subset** (every `regression/avm2_*` and `from_shumway/acid/*` member plus the AVM2 drawing
  ones), repeated on the merged tree against clean `a9b5c1748` with `--recompile`: 56 of 58 images identical; the same two
  renders move, both still pass, and no status changes but the fixtures and `acid-shapes-testing` (to pass).
- **Regression suite near the change** on the merged tree: all 20 `regression/` members of that subset pass or keep
  their status, and so do the three new fixtures. Fifteen more neighbours were run singly there (`getObjectsUnderPoint`, `pixelBounds`, picking, hit
  tests, `sprite_properties`, `displayobject_z` and others): all pass on the trace axis.
- **Not run**: no-graphics mode on the merged tree (no no-graphics-only code is touched; the headline rows except
  `acid-shapes-testing` passed there before the merge), the browser build, and any full suite.

## Mechanism

Owners (line numbers on the merged branch):
- `avm2_display.c`: `gfx_append_triangles` :11638, `gfx_build_pick_outline` :9742, `pick_outline_contains` :16420, `do_get_rotation_z` :14591, `do_set_rotation_z` :14596, `doc_get_objects_under_point` :16979, `transform_get_pixel_bounds` :14200, `draw_union_quad` :10860, `mouse_pick` :16746, `pk_hit_area` :16736
- `avm2_bitmap.c`: `read_dest_point` :649, `trunc_or_int_min` :627, `bd_perlin_noise` :1225, `unmul` :115
- `avm2_filters.c`: `strength_value` :243

1. **Triangles** (`avm2_display.c` `gfx_append_triangles`). The bounds took only the vertices of drawn triangles. They
   now take every vertex first, widened by the line. This covers `drawTriangles` and `GraphicsTrianglePath`.
2. **Points** (`avm2_bitmap.c` `read_dest_point`, `trunc_or_int_min`). x and y truncate to int; NaN, an infinity or an
   out-of-range value becomes INT32_MIN and the call copies nothing. `sourceRect` was already right. The same reader
   now serves `applyFilter`, `pixelDissolve`, `hitTest` and `alphaPoint`: unverified. `threshold` returns 0 then
   (unverified). `scroll`, `draw`'s `clipRect` and `fillRect` take no point and were not changed.
3. **`perlinNoise`** (`avm2_bitmap.c` `bd_perlin_noise`, `perlin_noise.h`). The AVM1 generator moved to a shared header.
   AVM2 stores the raw values, so a channel can exceed its alpha; `unmul` now caps such a channel at 255 instead of
   wrapping, which the stitched fractal ARGB dump needs. Both VMs cap octaves at 32 (an octave past that cannot reach
   an 8-bit channel, and a script may pass a huge count).
4. **`strength`** (`avm2_filters.c` `strength_value`). Converted in the constructors and setters, so the filter object
   reads it back before `filters` is set. The stored field grew from int16 to int32: 255 in 1/256 steps does not fit.
5. **Thick strokes** (`avm2_display.c` `gfx_build_pick_outline`, `pick_outline_contains`). See below.
6. **`rotationZ`** (`do_get_rotation_z`, `do_set_rotation_z`): writing it makes the object 3D with a float32 matrix; on
   a 2D object it reads 0. **`getObjectsUnderPoint`** (`doc_get_objects_under_point`): the receiver counts when its own
   drawing is hit; an invisible object, or a masked one whose mask is not hit, hides its whole subtree.
   **`pixelBounds`** (`transform_get_pixel_bounds`): whole pixels on the stage. **`curveTo`** (`draw_union_quad`): the
   turning point of the curve goes to the nearest twip.
7. **`hitArea`** (`mouse_pick`, `pk_hit_area`). The area's shape is tested instead of the sprite's own drawing and its
   children, visible or not, on the display list or not; the target is the sprite. The area sprite itself can still be
   picked in its own right when it is visible. Checked with a hand-assembled SWF and four clicks (own drawing, child,
   area, unrelated sprite): before `a`, `c`, `plain`; after `a` (by the area only), `plain`.

### The thick stroke rule, and what is fitted

Flash behaves as if it filled the two offset curves of the path with the nonzero rule: the outer side of a corner gets
the line's join, the inner side a plain straight edge. Past some width the inner curve turns inside out and its winding
cancels, which is the hole. Tested offline against the 100 captured lines:

| Variant | Lines missed |
|---|---|
| Even-odd winding | 61 |
| Nonzero, inner join through the corner point | at least 7 |
| Nonzero, straight inner join, sample at the point | 9 |
| The same, sample moved by (-5, 8) twips | 0 |

The 9 misses are exact ties and holes under a pixel wide. The offsets (-6,7), (-6,8), (-5,8) and (-4,8) all give 100 of
100. **The offset is a fitted constant with no derivation**; it is a quarter to two fifths of a pixel, so it can only
matter at an edge. The outline is built only when a line is at least as wide as the narrow side of what it goes round;
every other stroke keeps the old test.

### Thin evidence in `bounds_mode`

- Five lines say -0.75..64.25 reads x=0, w=65. "Drop the left fraction" and "clip to the stage" both fit. We drop the
  fraction. They differ for an object more than a pixel off the left or top edge.
- One line says a timeline TextField reads an empty box at its origin. We apply that to every TextField on the stage.
  If Flash fills the box once the field has been drawn, that is wrong for drawn fields.

## Refutations

- `w2-prep/VERDICTS.md` says fractional coordinates truncate. Only `destPoint` does. The `srcx=1.6` and `srcx=-0.6`
  lines of the same capture need `sourceRect` edges rounded to the nearest integer, which we already did.
- My first idea for `acid-shapes-testing`, that pen coordinates round to the nearest twip, is wrong: with it the row
  did not move. The 9.35 is a curve's turning point.
- The captured `hitArea` line is not in a fixture: its last count includes nine TextFields left on the stage by the
  text section, which another slot owns. `hitTestPoint` ignoring `hitArea` was right before the patch and still is.

## Not finished

- **`avm2/simplebutton_childevents_script_order`: NO-GO.** On frame 1 Flash runs the button states' frame scripts Down,
  Main, Up, Over; on frame 2 Main, Up, Down, Over. One recording gives no rule. Completion: FP32 traces of several
  buttons with the states placed in different orders, over three frames.
- **`acid-shapes-testing` image**: unchanged by this patch. Low-quality rendering, another slot's area.
- **The rest of `avm2_misc`** belongs to other slots; `regression/avm2_misc_rules` already holds the RegExp, URLStream,
  Graphics class and E4X sections. `split_probe.py` cuts any section out of the probe without a compiler.
- **`hitArea`, and the unverified point methods**: complete with the requests below.

## New unclaimed leads

- Does Flash also **paint** the hole in a thick closed outline? We paint it solid. Request 1.
- AVM1's `hitTest` with a shape flag uses the old union test for thick strokes; Flash probably has the same hole there.
- `rotationX`, `rotationY` and `scaleZ` still ignore writes. In Flash they should make the object 3D as `rotationZ` does.

## LOCAL ORACLE REQUESTS

Sources are in `w2-avm2-display-oracle/`; build the `.as` files with the `mxmlc` line of
`w1-avm2-transform-oracle/build_swf.sh`.

1. FLASH: `thick_stroke_paint`, image, 1 frame, direct. Is the centre of each of the four outlines white?
2. FLASH: `display_probe`, trace, 1 frame, direct. Settles `pixelBounds`, the four unverified point methods, `rotationZ`
   with a scale, a skew and NaN, and fractional pen coordinates.
3. FLASH: `hitarea_mouse`, trace, needs four real clicks at (10,10), (50,10), (110,10), (10,70). Expected by the
   documented rule: `documented_rule.txt`. The oracle has no mouse input, so this one is manual.
