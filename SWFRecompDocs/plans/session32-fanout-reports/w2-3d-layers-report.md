# w2-3d-layers: turned (3D) objects under filters, masks, blends and scales (s32, wave 2, implementation)

Slot branch `fanout/w2-3d-layers`. Patch: `w2-3d-layers.patch`, against `origin/master` `7d1a66d70`.
Mirrors: ruffle `8ac301c9348f` (cloned beside the download; the download script does not print its own SHA), flash-fixes applied 82.
**Grade with `categories=full` and `images=true`. Add the no-graphics leg:** `BitmapData.draw()` of turned objects runs there too. No recompiler change, no `--recompile` needed.

## Verdicts

| Item | Verdict |
|---|---|
| 1. Trace lines 16, 17, 20 | **GO, done.** The whole trace matches FP32 |
| 2. Picture at HIGH, 20 cells | **GO, done.** 20,152 px off by more than 16 before, 311 after. 17 of the 20 cells have none; the rest is antialiasing on the edges of masks and circles |
| 3. Picture at LOW | **GO, done.** 24,405 px before, 24 after. LOW has two rules of its own: the nearest texel, and whole-pixel corners |
| 4. Fixtures | **GO, done.** `regression/avm2_turned_layers_high` and `_low`, trace and picture from FP32 |
| 5. Blend modes inside a turned object; a filter or mask on a container that holds a turned child | **HOLD.** No capture shows them. They are drawn the old way. Mechanism: requests 4 and 5 below |

No corpus row is expected to flip.

## New files

- `ruffle-tests/tests/swfs/regression/avm2_turned_layers_high/`: `test.swf`, `test.toml`, `output.txt`, `output.expected.png` (both from FP32)
- `ruffle-tests/tests/swfs/regression/avm2_turned_layers_low/`: the same four
- this report and `w2-3d-layers.patch`

The SWF is the one `w1-3d-objects-oracle/turned_layers/make_swf.py` builds (history repo). No new `.c` or `.h` file.

**Changed, in the patch:** `avm2_display.c`, `avm2_bitmap.c`, `render_webgpu.c`, `render_webgpu.h`, `renderer.h`, `render_stub.c`, `avm2_globals.h`, `avm2_filters.h`, `render_canary_tests.txt` (at EOF).
**On the branch, not in the patch** (take them from the commit): `regression/README.md` (one row), `RUFFLE_VS_FLASH_DIFFERENCES.md` (section at EOF), `PROJECT_STATE.md` §2 item 3.

## Before and after (same box, `--mode=graphics`, lavapipe)

Before = clean `origin/master`. Pictures: channels that differ from FP32 by more than 16 / by more than 64, then pixels over 16.

| Test | Before | After |
|---|---|---|
| `regression/avm2_turned_layers_high` trace | mismatch, 3 lines (16, 17, 20) | pass |
| `regression/avm2_turned_layers_high` picture | 50,548 / 30,763, 20,152 px | 418 / 2, 311 px, max 71 |
| `regression/avm2_turned_layers_low` trace | mismatch, the same 3 lines | pass |
| `regression/avm2_turned_layers_low` picture | 60,708 / 32,513, 24,405 px | 66 / 49, 24 px, max 208 |
| `regression/avm2_turned_paint` picture | 15 / 0, 5 px, max 54 | the same counts (66 channels moved by at most 7) |
| `regression/avm2_turned_text` picture | 5,526 / 125, max 111 | 5,527 / 125, max 111 (59 channels moved by 1) |
| `avm2/displayobject_z` picture | 237 / 31, 135 px | the same bytes |
| `regression/avm2_turned_bitmap_{high,low}`, `avm2_turned_query`, `avm2_turned_container`, `avm2_rotation3d` | pass | pass, no text or byte moved |
| `avm2/displayobject_rotation_z`, `geom_transform`, `perspective_projection{,_basic,_center}`, `edittext_autosize_lazy_bounds_props`, shumway `TransformBasics`, `PerspectiveProjectionClass` | pass | pass, no text or byte moved |

Channels over 16 that are left, by cell. HIGH: cell 3 has 38, cell 7 has 207, cell 18 has 173. LOW: cell 7 has 45, 9 has 9, 13 has 3, 18 has 9. The other cells have 0.

## The rule each cell shows

Each rule was fitted offline to the FP32 picture first (numpy, one cell at a time) and then written into the runtime.

| Cell | Rule | Now |
|---|---|---|
| 0 plain, 4 `cacheAsBitmap`, 10 multiply | one flat bitmap over the projected quad; a cache changes nothing | exact (was exact at HIGH) |
| 1 blur, 2 drop shadow | the filter works on the flat bitmap, which is then turned; its reach makes the bitmap larger on each side | exact |
| 3 mask on the turned object | the mask is painted into the flat bitmap, unturned, as if the corner of the projected box (rounded like the outline, then down) were the bitmap's corner. One sample | 38 / 0 left, mask antialiasing |
| 5 alpha | for each shape, not for the group | exact (was) |
| 6 filtered child | inside the parent's flat bitmap; the child's filter reach makes the parent's bitmap larger too | exact |
| 7 masked child | inside the parent's flat bitmap | mask antialiasing left |
| 8 turned child in a turned parent | the parent's own drawing, the turned child and each flat sibling have a bitmap each, in display order | exact |
| 9 `scrollRect` | ignored: no crop, no scroll | exact at HIGH, 3 px at LOW |
| 11 turned mask | masks nothing and is not drawn | exact |
| 12, 13 scale 4, own and parent's | one texel for each unit of the object's own space, whatever the scale | exact at HIGH, 1 px at LOW |
| 14 `draw(turned)` | the drawn object's turn is ignored, but it still goes through the flat bitmap (half a pixel off, softened at HIGH, nearest at LOW) | exact |
| 15 `draw(sprite holding a turned one)` | projected, with the eye in the middle of the BitmapData and 55 degrees across its width | exact |
| 16, 17 `perspectiveProjection` | for the children of the object it is set on: the angle spans the stage's width, the centre is a point of that object's space | exact |
| 18 `opaqueBackground` | fills the whole bitmap, the transparent margin included | the circle's edge is left |
| 19 partly behind the eye | the quad is clipped at the eye | exact (was) |

**The outline of the quad** (cells 16 and 18, and any opaque edge): the picture inside is read half a pixel right and down, but the outline is not moved. It is filled like any Flash shape: corners
on whole pixels at LOW, on quarters at HIGH with four sub-scanlines and exact coverage in x.

**Trace 16 and 17 follow other numbers than the picture.** `getBounds` uses the script's angle over 500 px and a centre at (250, 250) of the stage, whatever `projectionCenter` says.
**Trace 20:** off the stage there is no perspective, and `width` and `height` are the flat size.

**LOW:** two reasons that HIGH does not have. The flat bitmap is read by the nearest texel, not bilinear, in every cell; and corners are on whole pixels, for the outline and for the mask of cell 3.

## What the patch does

- `render_webgpu.c`: `turned_layer_wgsl`, `turned_quad_params`, `turned_clip` (outline and texel lookup in the fragment shader); `turned_layer_open`, `turned_layer_resume` and `pad_set_textures` (filters inside a
  layer get textures of the layer's size); hooks in `render_webgpu_resume_pass` and `begin_offscreen_pass`. `render_webgpu_begin_turned_layer` has one more argument, `filters`.
- `avm2_display.c`: `avm2_flat_kind`, `avm2_flat_paintable`, `avm2_flat_bounds`, `avm2_turned_layer`, `avm2_render_flat`, `avm2_drawn_matrix`, `avm2_eye_enter`, `avm2_w3_see`; arms in `avm2_render_node`;
  `do_pp_scripted`, `xf3_eye_of`, `m3d_eye`, `m3d_getter_size` for the trace. `avm2_draw_*` serves `draw()`. What both need moved above the render gate, so builds without a renderer have it.
- `avm2_bitmap.c`: `bd_draw_turned`, `bd_turned_texel`; `bd_draw_shape_walk` split (`bd_draw_own_content`); `fb_glowlike_growth`, `avm2_filter_growth` (one place for a filter's reach).
- **Siblings:** `w2-filters` edits `fb_glowlike_region` and the filter passes, `w2-avm2-rules` edits `blend_complex`. Only the growth block at the top of `fb_glowlike_region` can conflict: keep the call to `fb_glowlike_growth`.

## Checks

- **Canary and gate, on the merged tree** (`render_canary.py`, clean master `ae76aa8fc` against this branch, both with `--recompile`): all standing tests that have files here, plus 43 rows that name a 3D
  property or draw, filter or mask in `regression/`. 304 tests, 344 pictures: **340 identical by md5, 4 moved**, all four in the ledger. No trace status changed but the two new fixtures. The commits on master since then hold only test
  results and README counts.
- **The same run on the older master** `f774a5167`: 299 tests, 336 pictures, the same four moved.
- **How the gate rows were found:** every mirrored SWF was inflated and searched for `rotationX/Y/Z`, `matrix3D`, `perspectiveProjection` and `PerspectiveProjection`: 50 rows, all in the run. Another 71 rows match only the
  one-letter name `z`, which is nearly always a class field; they were not run. `categories=full` covers them.
- **No-graphics:** both fixtures, `avm2_turned_query`, `avm2_turned_container`, `avm2_bitmapdata_draw_filtered`, `avm2_bitmapdata_draw_text_glyph_cx`, `avm2/displayobject_z`, `avm2/bitmapdata_draw_masks` pass. The first try did not
  link: `draw()` needs the turned-object maths in builds without a renderer, and it was behind the render gate.
- **AddressSanitizer** on `avm2_turned_layers_high` (before the merge): no memory error. LeakSanitizer lists buffers that are held until exit; none comes from the new code.

## Expected-flip ledger

| Row | Trace | Picture |
|---|---|---|
| `regression/avm2_turned_layers_high` | new row, pass | new, pass (418 of 420, 2 of 4) |
| `regression/avm2_turned_layers_low` | new row, pass | new, pass (66 of 70, 49 of 50) |
| `regression/avm2_turned_paint` | no change | bytes move, stays pass |
| `regression/avm2_turned_text` | no change | bytes move, stays pass |

No other row should move on either axis, in either mode.

## Not verified

- One sample each: the mask rule of cell 3, the scripted eye of 16 and 17 (which we apply to the children, not to the object itself).
- In `draw()`: a turned mask masks nothing, a filter on a turned object, and an eye set by a script. They follow the stage's rules; no capture shows them.
- The browser build was not made here (no emsdk). The shader has no feature the old one lacked except a loop and a 272-byte uniform.

## New unclaimed leads

- **Mask and circle edges at HIGH** are now all that is left in this probe (max 71). It is the general antialiasing of masks and curves, the same for flat objects.
- **A turned `Bitmap` at LOW** is still read bilinearly by us. Every other object is read by the nearest texel there, so Flash probably does the same for a `Bitmap`; `turned_paint` was captured at HIGH only.
- **`action.c` still misses ccache for each new stage size:** it reads `FRAME_WIDTH` and `FRAME_HEIGHT` at `:54903` to `:54910` and `:64403` to `:64407`. A test with a size not seen before costs about 40 s more here. `66ee80c7`
  took out the other per-test sizes; moving these two reads into `swf.c` would finish it.
- `getBounds` of a turned object that has a `scrollRect` still uses the rect; the picture does not.

## LOCAL ORACLE REQUESTS

All FP32 LNX, HIGH and LOW, trace and picture; `make_swf.py` of `turned_layers` is the pattern to extend.

1. Masks on a turned object: `rotationX`, three positions on the stage, with a filter too, with the mask as its child.
2. `perspectiveProjection` set on the turned object itself, on the root, and on two nested parents; `localToGlobal` under it.
3. A turned `Bitmap` at LOW, `smoothing` on and off.
4. Blend modes on a child inside a turned object, and on a turned container that holds a turned child.
5. A filter, and a mask, on a container that holds a turned child; a turned mask on a turned object.
6. `getBounds` and `width` of a turned object with a `scrollRect`.
7. `BitmapData.draw` of a sprite that holds a turned child: with a matrix, into a BitmapData that is not square, with a turned mask, and with a filter on the child.
