# w1-high-scan-cost: Flash's HIGH scan, cheap enough for real-time builds (IMPLEMENTATION) — SECOND DELIVERY

Status: final. Base: `origin/master` = `a41ad895`, merged into the branch. Upstream Ruffle of the tests: `8ac301c9`.

Master moved while this was measured. The full before/after check, the timings and the headline table are on `113df143` (gradients,
`241729ad` partial uploads, `cfe44c85` selected text). After that only `04647245` touched the renderer (`draw()` at HIGH uses the
same scan); it merged without a conflict, and 39 text, mask, stroke and `draw()` rows were run again on `a41ad895`, both ways.

## Verdicts

1. **GO, solid shapes: 300 moving shapes cost 2.2 ms a frame at `HIGH_SCAN=2` (before 9.3, off 1.3).** Goal: 4 ms.
   At `=1` they cost 5.1 ms (before 24.2): 4.7 times cheaper, but over the goal.
2. **GO, static scene: 1,302 vertices, against 26,988 for the triangles and 142,584 before.** Goal: at most twice the triangles.
3. **GO, embedded text is on bands too: 20 moving lines of 24 letters cost 1.4 ms (before 5.1, off 0.1)** and 2,313 vertices
   (before 132,868).
4. **No corpus picture moved.** 395 pictures of 295 tests (2 more HIGH tests have no picture) at HIGH are the same by md5 at
   `=1` and at `=2`; so are the LOW ones and every trace. `=2` equals `=1` on the same 323 pictures as before.
5. **One picture outside the corpus does move, and master is wrong there:** text under a mask with curved or slanted edges loses
   rows on master (white cracks). This patch draws it whole. See "A fault of master that this patch removes".
6. **Gradient and bitmap shapes gained nothing (300 moving: 10.0 ms at `=2`, before 10.2; 4% fewer
   instructions).** They keep the old rects, because any larger quad moves pixels. This is the open part of the goal, and it
   matters for real games. See "What is left".
7. **The real-time default stays 0** and the shader text there is byte-identical. The real-GPU time is not known: the new
   way moves work from the CPU to the fragment shader, so it must be timed before anyone turns it on.

## What is new since the first delivery

- Merged `a02a2584` (text at HIGH), `86167da2` (gradient steps), `e89027e4` (round joins, open rows), then `241729ad`, `cfe44c85`,
  `5a43aa96`, `113df143` and `04647245`.
- Selected text (`cfe44c85`): each colour of the object is one item; the opaque ones go to one set of bands together, a translucent
  one alone, as master composes them.
- Partial uploads (`241729ad`): a band holds the place of its rows in the buffer. `hqs_stage` now adds that before it stages the
  vertices, so a band that did not change is not sent again. Checked with `SWF_PARTIAL_UPLOAD=1`, the browser's setting.
- Text: every glyph is scanned by `hqs_fill` into the rows, `hqt_join` (8986) unites the glyphs of one colour row by row, so a
  sub-pixel that two letters share counts once, and the one item goes to the bands. "Advanced" glyphs stay finished rects.
- A translucent letter still gives its full pixels coverage 1024: `hqs_text_flush` sets it on the band's vertices, and the band
  keeps that value where all 16 sub-pixels are covered.
- `HQS_FS` keeps master's last lines (the stage colour) and takes `hq_cov` from the band. My `hq_c` is now `hq_flat`.
- `e89027e4` lets a row that is still open run to the end of the picture at HIGH, in `lqs_fill`. That merged without a conflict but
  would have been lost here, because the scan uses `hqs_fill`; the rule is now in both.

## A fault of master that this patch removes

`hqs_text_flush` sorts the spans by row and then calls `hqm_clip`, which cuts them span by span and so leaves them out of order;
`hqs_compose` needs row order and drops what comes late. Scene: `scan_text_mask.swf` (overlapping letters, two of three lines
translucent, a round mask). 2,963 pixels differ, by up to 240 levels.

Check: master plus one `qsort` after `hqm_clip` gives this patch's picture by md5, at `=1` (`9e1dba67`) and at `=2` (`70331e68`).
So nothing else differs in that scene. No corpus or regression row shows the fault. If this patch does not land, that one line is
worth landing by itself.

## New files

- `w1-high-scan-cost-bench/make_bench.py`, `.gitignore` (the allow rule for the five SWFs; nothing was force-added)
- `w1-high-scan-cost-bench/scan_moving_300.swf`, `scan_static_20.swf`, `scan_gradient_300.swf`, `scan_text_20.swf`, `scan_text_mask.swf`
- this report and `w1-high-scan-cost.patch`

No new source file and no new fixture. The only source file changed is `SWFModernRuntime/src/rendering/render_webgpu.c`.

## How it works now

Before, every run of pixels with the same coverage was its own rect of 6 vertices, and the CPU counted the coverage.

Now one quad (a "band") covers many pixel rows of a shape. Behind its vertices, in the same buffer, lie the left and right
ends of the filled stretches of each sub-pixel row. The fragment shader reads those of its own pixel row, counts the
covered sub-pixels and averages the colours in whole numbers, as `hqs_paint_run` did. A pixel is painted once.

| part | where (`render_webgpu.c`) |
|---|---|
| shader: vertex and fragment stage of a band | `HQS_VS_BAND` 614, `HQS_FS_BAND` 622 |
| vertex buffer also bound as read-only storage, group 0 binding 5 | `HQS_BINDINGS` 606 |
| crossings to spans per sub-row, without a sort | `hqs_fill` 8052 |
| later items cut out of earlier ones, so that nothing is painted twice | `hqs_visible` 8238 |
| pixel rows joined into bands while that is cheaper than another quad | `hqs_bands` 8380, `hqs_band` 8315 |
| rounding of a crossing in whole numbers | `lqs_add` 6212 (shared with LOW) |
| the open mask cuts the new span table | `hqm_clip` 9863 (ported from `w1-high-masks`) |

`hqs_compose` (the rects) stays for: gradients and bitmaps, translucent items that share pixels, shapes over 16,383 px wide.

## Cost

Same box, `-O2`, 101 frames, best of 3, thread CPU time inside the draw calls, GPU draws skipped. "Before" = clean `origin/master`.

| scene | mode | ms/frame | M instructions/frame | vertices/frame | vertex buffer KB/frame | all uploads KB/frame |
|---|---|---|---|---|---|---|
| 300 moving, 100 also turning | off | 1.29 | 27.7 | 195,900 | 2,132 | 2,170 |
| 300 moving, 100 also turning | `=1` before | 24.22 | 311.9 | 561,098 | 8,769 | 8,807 |
| 300 moving, 100 also turning | **`=1` after** | 5.13 | 91.2 | 5,286 | 658 | 696 |
| 300 moving, 100 also turning | `=2` before | 9.32 | 128.0 | 561,123 | 8,770 | 8,808 |
| 300 moving, 100 also turning | **`=2` after** | 2.19 | 37.8 | 5,285 | 658 | 696 |
| 20 static | off | 0.18 | 4.2 | 26,988 | 296 | 302 |
| 20 static | `=1` before | 0.24 | 16.0 | 142,584 | 2,228 | 2,234 |
| 20 static | **`=1` after** | 0.03 | 3.9 | 1,302 | 164 | 170 |
| 20 static | `=2` before | 0.24 | 16.0 | 142,596 | 2,232 | 2,238 |
| 20 static | **`=2` after** | 0.03 | 4.0 | 1,302 | 164 | 170 |
| 20 moving lines of text | off | 0.10 | 0.2 | 30,063 | 0 | 33 |
| 20 moving lines of text | `=1` before | 5.19 | 67.0 | 132,804 | 2,077 | 2,110 |
| 20 moving lines of text | **`=1` after** | 1.41 | 20.0 | 2,313 | 161 | 194 |
| 20 moving lines of text | `=2` before | 5.15 | 67.0 | 132,868 | 2,078 | 2,111 |
| 20 moving lines of text | **`=2` after** | 1.41 | 20.0 | 2,313 | 161 | 194 |
| 300 moving, gradients | off | 1.31 | 27.7 | 195,900 | 2,132 | 2,170 |
| 300 moving, gradients | `=1` before | 24.99 | 319.5 | 684,836 | 10,703 | 10,741 |
| 300 moving, gradients | **`=1` after** | 24.38 | 304.7 | 684,836 | 10,703 | 10,741 |
| 300 moving, gradients | `=2` before | 10.16 | 132.4 | 684,867 | 10,703 | 10,741 |
| 300 moving, gradients | **`=2` after** | 10.03 | 126.7 | 684,867 | 10,703 | 10,741 |

Off after the patch: 1.36 / 0.18 / 0.10 / 1.30 ms, the same vertices and pictures as before. The last pictures of these scenes have the same md5 before and
after, in all three modes. Times vary by up to 0.6 ms from run to run on this box; instructions do not. Text with the scan off is
drawn from the static region, so it uploads no vertices.

With `SWF_PARTIAL_UPLOAD=1` (vertex buffer KB per frame, `=2`, averaged over 101 frames): static 22.1 before, 1.6 after (only the first
frame sends anything), off 2.9; 300 moving 8,680 before, 652 after, off 2,111; text 2,058 before, 160 after. Same pictures as without.

The instruction counts are over the first 5 frames, with nothing kept yet, so they are higher than the average frame.

Growth with the number of moving shapes (ms/frame, measured on an earlier base, `e30d52b7`): linear before and after.

| shapes | off | `=1` before | `=1` after | `=2` before | `=2` after |
|---|---|---|---|---|---|
| 75 | 0.34 | 5.98 | 1.37 | 2.43 | 0.58 |
| 150 | 0.64 | 12.04 | 2.79 | 4.70 | 1.15 |
| 300 | 1.60 | 25.64 | 5.63 | 9.84 | 2.33 |
| 600 | 2.63 | 47.82 | 11.02 | 19.21 | 4.44 |

What the GPU does more: the quads shade pixels that turn out empty. Moving scene at `=1`: 84.0 M fragments against 68.3 M covered
(+23%); static scene +10% (counted on the first version of the bands, same quads). Each runs a loop of up to 8 slots.

## The leads, one by one

M instructions/frame, moving scene, first 5 frames, measured step by step on the first base (`2ebe3ad2`), so the last digits differ from the table above.

| lead | result |
|---|---|
| 1 profile | `=1` before: `hqs_compose_all` 25%, `hqs_paint_run` 18%, `lqs_fill` 14%, `memcpy` 9%, `lqs_add` 8%, `hqs_rect` 8%, `lqs_bent` 5%, `qsort` 5%. Composing and writing rects was over half, not the scan. After: `hqs_fill` 29%, `lqs_add` 18%, `lqs_bent` 17%, `hqs_band` 12%, compose 11%. |
| 2 + 3 bands | done together: `=1` 317 -> 105, `=2` 129 -> 43. Lead 2's rects with a triangle inside would still have cost 6 vertices per edge run. |
| 5 the scan | no `qsort` (part of the line above); whole-number rounding: `=1` 105 -> 96, `=2` 43 -> 39. |
| 4 reuse under translation | **not done.** Shapes that do not turn already hit the 16 kept phases at `=2`; nearly all of the 2.2 ms is the 100 turning ones, which no translation key helps. I estimate at most 0.3 ms (an estimate, not measured). Reopen if a real game shows many moving shapes that miss `hqs_kept`. |

Fixed point for the whole edge walk was not tried: it must reproduce the float ties of `lqs_bent`, which `w1-high-curves` owns.

## Checks

| check | tests | result |
|---|---|---|
| HIGH, `=1` and `=2`, before and after | 295 | 395 pictures each: 0 moved; 0 traces moved |
| LOW, on this base (every fourth test, and all new ones) | 80 | 102 pictures: 0 moved; 0 traces moved |
| again on `a41ad895`, `=1` and `=2` (text, masks, strokes, `draw()`) | 39 | 36 pictures each: 0 moved; the same trace verdict, line for line |
| LOW, all of them, on the earlier base `e30d52b7` | 283 | 401 pictures: 0 moved |
| canary tests outside those lists (no picture) | 13 | 12 pass before and after; `avm2_gradient_focal_steps` fails before and after |
| the scenes of `w1-high-scan-cost-bench`, off / `=1` / `=2` | 5 | same md5, except `scan_text_mask` (above) |
| `lqs_add` old against new, 100 M random and tie values, SWF 5 and 8 | - | 0 differ |
| browser form, `-fsyntax-only`, `HIGH_SCAN` 0/1/2/default and `MSAA_SAMPLES=1` | - | 0 errors, the same 7 warnings as before |
| WGSL text at `HIGH_SCAN=0` and at LOW | - | byte-identical to before |

- The lists hold every regression and render canary test that has a picture, so the canary was not run a second time as such.
- The rows the coordinator named are in the table below; their recompiled code was made anew (`--recompile`), as master changed the recompiler.
- `regression/avm2_gradient_focal_steps` (new in master, trace only) fails on this box on clean master too, with the same output as with
  the patch: one colour level on some far radial samples. Not from this patch. Why was not looked into; if CI passes it on master, it must pass
  with the patch too.
- Every other test passes its trace. The whole regression suite was not run (the brief forbids it); the no-graphics build does not
  compile this file.
- The browser check used stub Emscripten headers: there is no `emcc` on this box. No browser build was made or run.
- `#ifdef` arms changed: `MSAA_SAMPLES != 1 && HIGH_SCAN` (built and run), its `#else` (built and run), `__EMSCRIPTEN__` (syntax only).

### Headline tests, clean master against the patch

| test | before (md5 of the first picture) | after |
|---|---|---|
| regression/avm2_text_high | PASS; `=1` 999c3c06; `=2` 6c08182e | PASS; `=1` 999c3c06; `=2` 6c08182e |
| regression/avm2_turned_text | PASS; `=1` 79ed3728; `=2` 264ecacc | PASS; `=1` 79ed3728; `=2` 264ecacc |
| regression/avm1_embed_mixed_style_v8 | PASS; `=1` 026cee01; `=2` 026cee01 | PASS; `=1` 026cee01; `=2` 026cee01 |
| from_shumway/acid/acid-text-2 | PASS; `=1` 0e570c71; `=2` 95d45831 | PASS; `=1` 0e570c71; `=2` 95d45831 |
| visual/edittext/edittext_selection_color | PASS; `=1` e9b7505d; `=2` e9b7505d | PASS; `=1` e9b7505d; `=2` e9b7505d |
| regression/avm2_arc_joins_high | PASS; `=1` 97beb16d; `=2` 97beb16d | PASS; `=1` 97beb16d; `=2` 97beb16d |
| regression/avm1_turned_widths_high | PASS; `=1` 32e36b07; `=2` 8110b1bb | PASS; `=1` 32e36b07; `=2` 8110b1bb |
| avm2/graphics_draw_triangles | PASS; `=1` 6d9ba69d; `=2` 6d9ba69d | PASS; `=1` 6d9ba69d; `=2` 6d9ba69d |
| avm1/mask_with_drawing | PASS; `=1` c19e92c7; `=2` c19e92c7 | PASS; `=1` c19e92c7; `=2` c19e92c7 |
| from_shumway/acid/acid-mask | PASS; `=1` c80c812a; `=2` c80c812a | PASS; `=1` c80c812a; `=2` c80c812a |
| from_shumway/acid/acid-shapes | PASS; `=1` 2e0da9d8; `=2` 18c924d5 | PASS; `=1` 2e0da9d8; `=2` 18c924d5 |
| regression/avm1_mask_edges_high | PASS; `=1` 158dd6c4; `=2` 158dd6c4 | PASS; `=1` 158dd6c4; `=2` 158dd6c4 |
| regression/avm2_mask_edges_high | PASS; `=1` c26f2162; `=2` c26f2162 | PASS; `=1` c26f2162; `=2` c26f2162 |
| regression/avm2_thick_curve_paint | PASS; `=1` cdb98e4b; `=2` 438d7a54 | PASS; `=1` cdb98e4b; `=2` 438d7a54 |
| regression/avm2_timeline_gradients | PASS; `=1` 3b3bc6b3; `=2` 3b3bc6b3 | PASS; `=1` 3b3bc6b3; `=2` 3b3bc6b3 |
| regression/avm2_bitmap_objects_high | PASS; `=1` 18a26d39; `=2` 2158673a | PASS; `=1` 18a26d39; `=2` 2158673a |
| regression/avm2_turned_gradient_ties | PASS; `=1` abce18cb; `=2` abce18cb | PASS; `=1` abce18cb; `=2` abce18cb |
| regression/avm1_child_shapes_high | PASS; `=1` a46dce26; `=2` 0f931a63 | PASS; `=1` a46dce26; `=2` 0f931a63 |
| regression/avm2_child_shapes_high | PASS; `=1` a46dce26; `=2` 59bdf17b | PASS; `=1` a46dce26; `=2` 59bdf17b |

## Expected-flip ledger

| axis | flips |
|---|---|
| trace | none |
| pixel, HIGH | none, not even an md5 |
| pixel, LOW | none, not even an md5 |

Any row that moves on CI is a fault of this patch. Grade with `mode=graphics`; `categories=all` plus `misc`. No recompiler or AVM2 change.

## Refuted on the way

- **Bands for gradients and bitmaps.** Built and measured: 300 gradient shapes 2.3 ms at `=2`, 5.5 ms at `=1`. But 5 pixels of
  `regression/avm2_timeline_gradients` and 44 of `regression/avm2_bitmap_objects_high` moved by one level, since one large quad
  is interpolated differently from many small ones. Since `53fc8a94` the walk of a linear ramp also starts at the rect's corner,
  so today I expect more to move (not measured). The code is in the branch's history at `5d447efd` (it then still had the shader's gradient arm).
- **Reading the `colors` buffer in the fragment stage.** The software GPU's compiled shader crashed on it when colour writes are
  off (clip masks: 10 tests). The band's own table has the colours. `avm1/mask_with_drawing`, a canary member, catches this.

## What is left

- **Gradient and bitmap shapes at speed.** HOLD. Mechanism: the band must know where each row's span starts and hand the ramp
  walk that position, instead of an interpolated one; the walk (`GRAD_WALK_VS`) then starts at Flash's own place rather than "up to a
  few px late". Pictures will move, so it needs Flash captures of slanted gradient edges at HIGH, or the maintainer's word that a
  level on a few pixels is fine for real-time builds only (`=2`).
- **`HIGH_SCAN=1` at 5.1 ms.** The scan itself is what remains (65% of it). Mechanism: keep the turning shapes' edges and walk them in
  fixed point. `=2` is the mode meant for real time and meets the goal.
- **Real-GPU timing.** The coordinator's, below.

## For the real-GPU timing

Put the two SWFs (and `scan_text_20.swf`, and `scan_gradient_300.swf`, the case that did not get cheaper) in one directory `D`, then:

- off: `EMCC_CFLAGS=-DHIGH_SCAN=0 SWFRecomp/scripts/build_swf_batch.sh D --docs-dir docs2 --namespace scan_off`
- on: `EMCC_CFLAGS=-DHIGH_SCAN=2 SWFRecomp/scripts/build_swf_batch.sh D --docs-dir docs2 --namespace scan_on`

I could not run these lines here (no `emcc`). Check in the page's source or by eye that the second build really has it: its shape edges have 17 levels, not 5.
The devices need a storage buffer that is also a vertex buffer; WebGPU allows it, and the default limits are kept
(5 storage buffers in the vertex stage, 2 in the fragment stage, limit 8).

## New unclaimed leads

- `MAX_DYNAMIC_VERTICES` is 2,097,152 when `HIGH_SCAN` is on (32 MB on the GPU and as much for each CPU mirror). It was sized for
  1.1 M rect vertices. Bands need about a hundredth for solid shapes; it can shrink once gradients use them too.
- Off is not free either: 1.3 ms for the same 300 shapes, spent outside the scan.

## LOCAL ORACLE REQUESTS

- `w1-high-scan-cost-bench/scan_text_mask.swf`, frame 1, 640 x 480, Flash Player 32: is masked text whole, and are its edges as
  here? With that picture the scene can become a `regression/` fixture; no row covers text under a curved mask today.
