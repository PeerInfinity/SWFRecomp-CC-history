# s32 w1-lowq-scenes: the blend scenes, slanted crops and text at quality LOW

Branch `fanout/w1-lowq-scenes`, merged with `origin/master` `7d1a66d70` (it applies there with no conflict). The patch is `git diff --binary` against that commit, because it carries fixture SWFs and PNGs. Runtime and recompiler both change.

**New files**

- `ruffle-tests/tests/swfs/regression/lowq_avm2_text/`: `Test.as`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png` (the FP32 LOW capture)
- `ruffle-tests/tests/swfs/regression/lowq_static_text/`: `create_test_swf.py`, `test.swf`, `test.toml`, `output.txt`, `output.expected.png` (the FP32 LOW capture)
- `SWFRecompDocs/plans/session32-fanout-reports/w1-lowq-scenes-oracle/`: `README.md`, `lowq_static_text/{create_test_swf.py,test.swf,test.toml}` (the capture request, answered; report folder only)

Also edited: `ruffle-tests/render_canary_tests.txt` (two members), `ruffle-tests/tests/swfs/regression/README.md` (two rows).

## Verdicts

| goal | verdict |
|---|---|
| 1. Ten blend scenes | **GO, solved.** 42 to 49 wrong px -> 0 in nine rows; `hardlight` passes with 1 to 4 levels of difference left, inside its tolerance. One rule. |
| 1. `layer_alpha`, `layer_erase`, `alpha_no_layer`, `erase_no_layer`, `regression/avm2_layer_group_{alpha,erase}` | **GO, solved.** All 0 px. Two more rules. |
| 2. Masks and backgrounds | **Solved by `w1-lowq-curves`** (curved edges). I checked: 0 px on clean master and with this patch. |
| 2. `avm2/symbol_class_conflict` | **GO, solved.** 180 -> 0 px. It was AVM2 text. |
| `avm2/displayobject_scrollrect` (handed over by `w1-lowq-curves`) | **GO, solved.** 43 -> 0 px. |
| 3. AVM2 text at LOW | **GO.** Capture 3,019 -> 8 px. It is a fixture. |
| 3. Static text, scaled and rotated AVM1 fields | **GO, with one tie open.** 5,470 -> 106 px outside the "advanced" row; 93 of the 106 are one letter. It is a fixture. |
| 3. "Advanced" (FlashType) static text | **HOLD.** Flash keeps it anti-aliased at LOW; we do not. Completion: the anti-aliased glyph path of HIGH, used at LOW for that text only. |
| 4. `acid-gradient-2`, `graphics_gradients` | **Solved on master by others** (`w1-lowq-curves`, `w2-gradients`, `w2-lowq-strokes`). Both show 0 px over 2 levels, with and without this patch. |

## EXPECTED-FLIP LEDGER

**Pixel axis, corpus and `regression/`: 18 image comparisons fail to pass, 0 pass to fail.** Wrong px (more than 2 levels) against the golden on master:

| test | clean master | patch |
|---|---|---|
| `visual/blend_modes/add` | 42 | **0** |
| `visual/blend_modes/darken` | 44 | **0** |
| `visual/blend_modes/difference` | 49 | **0** |
| `visual/blend_modes/hardlight` | 1,388 | **1,340** (within its tolerance: passes) |
| `visual/blend_modes/invert` | 42 | **0** |
| `visual/blend_modes/lighten` | 43 | **0** |
| `visual/blend_modes/multiply` | 44 | **0** |
| `visual/blend_modes/overlay` | 42 | **0** |
| `visual/blend_modes/screen` | 44 | **0** |
| `visual/blend_modes/subtract` | 44 | **0** |
| `visual/blend_modes/alpha_no_layer` | 49 | **0** |
| `visual/blend_modes/erase_no_layer` | 49 | **0** |
| `visual/blend_modes/layer_alpha` | 868 | **0** |
| `visual/blend_modes/layer_erase` | 91 | **0** |
| `regression/avm2_layer_group_alpha` | 868 | **0** |
| `regression/avm2_layer_group_erase` | 91 | **0** |
| `avm2/symbol_class_conflict` | 180 | **0** |
| `avm2/displayobject_scrollrect` | 43 | **0** |

**New rows, both pass:** `regression/lowq_avm2_text` (3,019 px on clean master, 8 px with the patch; budget 24 channels), `regression/lowq_static_text` (8,285 px on clean master, 2,921 px with the patch; budget 12,564 channels; 2,815 px of both are the "advanced" row).

**Trace axis:** no existing row changes. The two new rows pass, in graphics and in no-graphics.

**HIGH:** no change.

**Grading:** `categories=full`, `images=true`, and a rebuilt recompiler with `--recompile` (the recompiler emits glyph outlines for AVM2 fonts at LOW). Add one no-graphics run: `tag.c` is compiled for AVM1 tests in that mode too, and an earlier state of this patch broke that build (fixed; see "Checks").

## Rows that still fail but move

The upstream goldens of these rows are Ruffle's. The right column is the one that counts.

| row | against its golden | against an FP32 LOW capture |
|---|---|---|
| `text/auto_size/height` | 234 -> 2,598 | 2,509 -> **1** |
| `text/auto_size/width` | 306 -> 5,208 | 5,028 -> **6** |
| `text/auto_size/return` | 135 -> 2,060 | 2,596 -> **849** (one line is placed differently; the rest is exact) |
| `visual/filters/bevel` | 60,076 -> 60,995 | 28,172 -> **13,495** |
| `visual/filters/bevel_full` | 67,641 -> 67,831 | 35,143 -> **26,137** |
| `visual/filters/bevel_inner` | 29,666 -> 28,955 | 26,167 -> **22,942** |
| `visual/filters/bevel_outer` | 52,363 -> 52,872 | 31,745 -> **25,083** |
| `visual/filters/displacement_map` | 20,641 -> 20,550 | 36,163 -> **29,162** |
| `visual/filters/drop_shadow` | 16,698 -> 16,692 | 3,472 -> **1,487** |
| `visual/filters/drop_shadow_angles` | 25,329 -> 25,086 | 3,683 -> **1,235** |
| `visual/filters/glow` | 14,382 -> 14,461 | 2,924 -> **1,208** |
| `visual/filters/glow_with_alpha_strength` | 35,100 -> 35,754 | 7,830 -> **3,825** |
| `visual/filters/glow_without_composite_source` | 14,499 -> 14,576 | 3,389 -> **1,232** |
| `visual/filters/blur_size_grows` | 38,913 -> 38,806 | 139 -> 160 (**21 more**, see below) |
| `from_shumway/acid/acid-filter` | 100 -> 16 | 100 -> **16** |
| `from_shumway/acid/acid-blend` (passes before and after) | 9,235 -> 9,192 | 9,233 -> **9,190** |
| `visual/fonts/font_lookup_as3` | 4,628 -> 5,496 | 17,749 -> 16,833 (measured on the first gate's trees) |
| `fonts/embed_matching/match_style` | 184 -> 1,393 | none at LOW; the only capture is HIGH |
| `fonts/embed_matching/fallback_preferences` | 1,385 -> 8,549 | none at LOW; the only capture is HIGH |

`blur_size_grows` is the one row where more px differ from Flash. A stroke point there sits exactly on a half px (y = 184.5), and the blur spreads the choice over 6,515 px. On those px the total error halves (15,876 -> 7,298 levels), but more of them land just over the 2-level limit. I keep the rule.

**flash_fixes candidates** (I did not edit `fixes.json`). The captures are in `SWFRecomp-CC-history:SWFRecompDocs/plans/session28-fanout-reports/lowq-corner-rule/flash_rest/`:

- `text__auto_size__height__output.low.png`, `text__auto_size__width__output.low.png`, `text__auto_size__return__output.low.png`

The first two should then be within a few px of passing; `return` stays failing. The filter rows also have Flash captures (`session28-fanout-reports/lowq-recapture/png/visual__filters__*`), and swapping those goldens would make the track measure the right thing, but none would pass. `visual/filters/blur_size_grows` is the closest: `lowq-recapture/png/visual__filters__blur_size_grows__output.low.png`, 160 px off against 38,806 for today's golden.

## The rules

All in `SWFModernRuntime/src/rendering/render_webgpu.c` unless another file is named.

1. **A tie follows the object, not the stage (`lqs_pt`).** A shape's point is `A p + t`. Flash rounds the linear part to a whole px, ties to even, and then adds the object's translation, itself rounded. We rounded the sum. At an odd translation the tie went the wrong way, on one edge of the logo and one of the background: those were the 42 to 49 px that every blend scene shared. The stage's own offset rounds down (`from_shumway/gradientTransform`, 0.648 -> 0).
2. **An ALPHA child erases where it paints alpha 0 (`fs_alpha_mark`, `fs_alpha`).** The child's gradient starts at alpha 0, and Flash multiplies the group by it. We could not tell "painted with alpha 0" from "not painted". Painted px now leave a mark in the child layer. LOW only.
3. **A LAYER group is laid down with `s + floor(d * (256 - a) / 256)` per channel (`fs_layer`).** The fixed-function blend rounds differently by up to 2 levels. LOW only.
4. **Text rounds in three steps (`lowq_scan_glyphs`).** The text object's translation, then each pen relative to it, then the outline relative to its pen; each to whole px, ties to even. The outline is then filled like any shape. This holds for AVM2 fields, static text, and scaled or rotated AVM1 fields.
   - The object's translation must be the exact one. The composed slot of a static glyph is rounded to whole twips, which made false ties.
   - "Advanced" text and device fonts are left alone.
5. **A scrollRect crop is a filled shape (`avm2_push_scroll_rect_mask`, `avm2_display.c`).** A slanted crop was still drawn as triangles into the stencil.

**Refuted on the way** (wrong px on the `lowq_avm2_text` capture; the final rule gave 52 before the curves work landed):

| rule | px |
|---|---|
| outline placed at the exact pen | 2,508 |
| pen rounded down | 3,997 |
| pen rounded in stage space | 842 |
| the same, halves up | 825 |
| object translation rounded down | 1,020 |
| pen relative to the object, halves up | 92 |

Also refuted: rounding a filtered object's translation down. The first gate caught it (`acid-filter` 100 -> 360); it rounds to nearest.

## Checks

**Final LOW gate, clean master `ae76aa8f` against this branch on that commit, same box:** 273 of 273 rows rendered and compared, 0 pass to fail, traces identical. Every number in this report is from it unless it says otherwise. Master has only gained results files since.

**HIGH gate, clean master `b1cb496b7` against the patch on that commit:** 151 of 151 rows byte-identical, traces identical. After the later merges I repeated 55 of them (text, fonts, blends, masks, scroll rects, gradients) on `ae76aa8f`: byte-identical. I did not repeat the other 96; the patch has not changed at HIGH since.

**No-graphics, 8 rows, all pass:** the two new fixtures, `acid-stroke-0`, `blend_modes/add`, `lowq_glyph_probe_df2`, `avm2/{displayobject_scrollrect,mouse_pick_scroll_rect,hit_test_scroll_rect}`. An earlier state of the patch did not compile there for AVM1 tests at LOW: a helper in `tag.c` used the renderer's context. It is now built in graphics only.

**Two earlier LOW gates** (260 rows on `da00181c6`, 266 on `b1cb496b7`) gave the same flips. `avm2/away3d_advanced_shallow_water_demo` timed out there under load; alone it uses the same CPU time as clean master, and in the later gates it finishes.

**Goldens:** both trees had `apply_flash_fixes.py` run before grading. Upstream tests are Ruffle `8ac301c9348f` (`ruffle_commit.txt`).

**Conflict with `w2-lowq-strokes`:** it kept "points round down" in `lqs_stroke` for strokes under 1 px wide, where I had removed the rule. I kept master's rule and changed only the other branch. The two variants render 38 stroke rows identically.

## What is left

- **`regression/lowq_static_text`, 93 px: one letter whose pen is exactly on a half px (214.5).** Flash goes up, we go to even (214). Every other half in the captures goes to even. *Completion: oracle request 1.*
- **`regression/lowq_static_text`, 13 px,** single pixels in the rotated cells.
- **`regression/lowq_static_text`, 2,815 px: the "advanced" row.** See the verdict table.
- **`regression/lowq_avm2_text`, 8 px,** single pixels.
- **`visual/blend_modes/hardlight`:** up to 4 levels on 1,340 px, inside the tolerance. Windows and Linux Flash differ there too.

## New unclaimed leads

1. **"Advanced" static text is anti-aliased at LOW in Flash.** The capture's row 7 has grey px and no other row does.
2. **`text/auto_size/return`:** one text line (y 258 to 275) is placed differently from Flash; everything else is exact. A layout matter, so perhaps `w2-embedded-text`.
3. **`fonts/embed_matching/{match_style,fallback_preferences}` cannot be graded at LOW.** Their AVM2 roots render HIGH in the captures whatever the quality asked for. The pixel move above rests on the rule from the other captures.
4. **The AVM1 scrollRect crop** (`tag.c`) still draws triangles. I left it: no AVM1 row has a slanted crop at LOW, so there is nothing to grade it on.
5. **RvF entry to add:** "a painted alpha-0 child pixel erases the layer" is ready in `SWFRecomp-CC-history:SWFRecompDocs/plans/session30-fanout-reports/w1-lowq-residues-report.md` §7. Its "Decision" line should now say that we match Flash at LOW.

## LOCAL ORACLE REQUESTS

1. **FLASH, image, LOW, direct:** static text with pens at exactly .5 px, both signs, both parities, flat. Decides the tie of the 93 px letter. `regression/lowq_static_text/create_test_swf.py` builds the text; only the column offsets need to change.
2. **FLASH, image, HIGH, `--screen`:** `visual/blend_modes/layer_alpha` and `layer_erase`. Decides whether rules 2 and 3 also hold at HIGH; they are off there today.

## Functions touched

- **`render_webgpu.c`:** `lqs_pt`, `lqs_edges`, `lqs_stroke` (the macro that rounds a point, only), new `lowq_scan_glyphs`, `lowq_scan_dynamic`, `lowq_scan_restage`, `render_webgpu_draw_shape`; new `fs_alpha_mark` and its pipelines in `create_pipelines`, `draw_pipeline`, `restore_draw_pipeline`, `render_webgpu_open_pass`, `render_webgpu_end_clip_mask`; `child_layer_wgsl`, `ensure_child_layer_resources`, `render_webgpu_begin_child_layer` (new mode argument), `render_webgpu_begin_nested_filter`; `blend_mode_is_trivial_layer`, `blend_mode_is_complex`, `blend_layer_wgsl_frag`, `blend_shader_defs`, `render_webgpu_ensure_blend_resources`, `render_webgpu_free`.
- **`render_webgpu.h`, `renderer.h`, `render_stub.c`:** the mode argument.
- **`tag.c`:** new `lowq_glyph_path`, `lowq_static_glyph`, `tf_low_glyph_path`; `textfield_glyph_render_cb_impl`, `render_single_object`, `render_display_list`, `tagRerenderFrame`, `tagShowFrame`, `tagDefineText`, `tagCSMTextSettings`.
- **`avm2_display.c`:** `avm2_glyph_raw_add`, `avm2_flush_glyph_batch`, `avm2_render_glyphs`, `avm2_render_text`, `avm2_render_statictext`, `avm2_render_filtered`, `avm2_render_node`, `avm2_push_scroll_rect_mask`.
- **`avm2_text.c`:** new `avm2_text_low_aliased`. **`swf.h`, `avm2_abc.h`:** one and three new fields.
- **`SWFRecomp/src/abc/abc_timeline.cpp`:** `parseGlyphShape`, `FontDef`, and the emission of raw glyph outlines (LOW builds only) and of the "advanced" flag of static text.
