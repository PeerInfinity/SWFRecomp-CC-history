# w4-scan-gradients: gradients on the HIGH scan's bands, and moving text kept between frames

Session 33 (dual-axis #25), wave 4, IMPLEMENTATION. Branch `fanout/w4-scan-gradients`, patch
`w4-scan-gradients.patch` (one file: `SWFModernRuntime/src/rendering/render_webgpu.c`). Before leg: `origin/master` at
`3974aed1`, merged into the branch before the final checks.

## Verdicts

1. **Where the 33 ms went (item 1): rects, not WebGPU calls.** On clean master, `scan_gradient_300` at `HIGH_SCAN=2` makes
   **114,000 rects (684,531 vertices, 10.7 MB) a frame** where the same shapes without ramps make 5,293 vertices (0.66 MB).
   Making, sorting and copying them takes two thirds of the frame's 88.9 M instructions (`hqs_compose` 25 %, `hqs_paint_run`
   16 %, `memcpy` 20 %, `hqs_rect` 8 %). The WebGPU calls are the same in both movies: 1 pass, 300 draws, 7 buffer writes (1.9 with
   the browser's partial uploads), and no ramp texture writes, because the ramps are static.
2. **Gradients now scale like plain fills (item 2): done, target met on the CPU.** Gradient groups go on the bands, one quad per
   item. The fragment stage counts each item's sub-pixels and reads the ramp entry at the pixel's corner. At `HIGH_SCAN=2`, 300
   gradient shapes cost **27.2 M instructions a frame against 88.7 before, and 27.0 for 300 plain shapes** (target: at most
   2× plain, so 54). Vertex bytes fall from 10.7 MB to 0.73 MB. The ratio of gradients to plain shapes is 1.00 to 1.01 at
   75, 150, 300 and 600 shapes, so the growth is now the plain growth. At `HIGH_SCAN=1` (graded): 233.2 → 70.2 M (plain: 69.9).
   The page's milliseconds are the coordinator's to time (section "Browser").
3. **Text (item 3): the premise is refuted, and the moving case is cheaper.** "20 fields that stand still" is not what
   `scan_text_20` is: its lines move every frame, and a third of them turn. Text that does stand still was already kept between
   frames: 2.1 M instructions against 1.0 M with the scan off. For the moving lines, the key of kept text now holds the
   quarter-pixel phase the scan reads, in place of the exact position. That brings **17.4 → 12.5 M** a frame. The rest is the
   turning third, which needs a new scan for every new angle. The 0.4 ms target is out of reach for this movie.
4. **No graded row moves.** On 215 gradient, morph, text and regression rows, at `HIGH_SCAN=1` and `=2`, the switches on and off
   gave **230/230 pictures identical, with no trace or image status change**. On the other 149 rows of the render canary list, the
   same A/B gave 162/162 identical at both modes. Clean master against the patch on the 83 gradient and text rows gave 78/78
   pictures identical, with the same trace and image status, at both `=1` and `=2`. The gradient pixels are meant to stay byte-identical: a linear ramp's walk still starts where `hqs_compose` started a rect (`hqs_run_x0`, below).
5. **EXPECTED-FLIP LEDGER: empty.** No trace row and no pixel row is expected to change, at any mode or category.

## New files

None in the repository's source or tests. Delivered: this report and `w4-scan-gradients.patch`. The still-text movie used for
item 3 is built by the code in the appendix (built with `make_bench.py` from `w1-high-scan-cost-bench/`); it is not committed.

## Switches (kill switches, both default on)

- `SWF_SCAN_GRADIENT_BANDS=0` puts gradient groups back on the rects (`hqs_compose`).
- `SWF_TEXT_PHASE_KEY=0` restores the exact key of kept text (it only acts at `HIGH_SCAN=2`).

Both are read through `lowq_scan_opt`, like the scan's other switches. In the browser `getenv` gives nothing, so both are on.

## Where the 33 ms went (item 1)

Movie `scan_gradient_300` (the bench's own SWF, md5 `56d17f5f`), native graphics build, `-O2`, Dawn's null backend (`RENDER_NULL=1`),
callgrind over frames 4 to 13, counters from `-DRENDER_COUNTERS` (`w1-gpu-uploads`' harness). Clean `origin/master`, `HIGH_SCAN=2`:

| what | per frame |
|---|---|
| instructions, all of the program (scripts, renderer, Dawn's front end) | 88.9 M (plain shapes, same movie without ramps: 27.0 M) |
| `hqs_compose` (runs of equal pixels, one rect per run and item) | 22.5 M (25 %) |
| `hqs_paint_run` | 14.1 M (16 %) |
| `memcpy` (kept rects copied into the staging copy, then the upload copy) | 17.7 M (20 %) |
| `hqs_rect` (6 vertices per run) | 7.4 M (8 %) |
| `qsort` + `hqs_span_cmp` (spans of 2-item groups) | 3.4 M (4 %) |
| the scan itself: `hqs_fill`, `lqs_bent`, `lqs_add`, `lqs_edges` | 17.6 M (20 %), the same as for plain shapes |
| vertices drawn | 684,531 (114,000 rects), against 5,293 for the plain movie |
| bytes written to the GPU | 10.7 MB (vertex buffer 10.7 MB), against 0.66 MB; browser setting `SWF_PARTIAL_UPLOAD=1`: 9.6 MB in 1.9 calls |
| `wgpuQueueWriteBuffer` calls | 7 (1.9 with partial uploads), as for plain shapes |
| draw calls, passes, pipelines, bind groups | 300, 1, 1, 4: as for plain shapes |
| ramp entries uploaded | none per frame (`wgpuQueueWriteTexture` 0): the ramps are static |

So the gradients cost nothing in the number of WebGPU calls: one pass, 300 draws, 7 writes either way. Their whole price is the
rects: about two thirds of the instructions are spent making, sorting and copying 114,000 rects, and the frame sends 16 times the
bytes. The page lost 11 times its frame (5.4 to 36.5 ms) where the instructions grew 3.3 times; my guess, not measured, is that
the browser's own copies of those bytes (into shared memory, then in the GPU process) make the difference. Steps along a row do not exist on the CPU: the walk
of the ramp runs in the fragment stage (`GRAD_WALK_VS`, `walk_t`) on both paths.

## How it works now (item 2)

`hqs_bands` (render_webgpu.c) took only groups of opaque colours. A group with a gradient now goes on **per-item bands**:

- One data block per band, as before: header, a slot table, then the span ends of the 4 sub-rows per pixel row and slot. New in the
  header: `y` bit 30 (per-item) and `g << 16` (items in the band). The slot table's `x` names the slot's item (`| 0x100` for a colour,
  whose RGB follows as before); an item table of `g` entries follows, `x` = the item's style word y.
- One quad per item over that block, in item order. The item's number rides in bits 20 to 24 of the vertex style word (a band
  has no coverage there); `HQS_VS_HEAD` reads the item's paint from the item table.
- The fragment stage (`HQS_FS_BAND`, per-item branch) counts the sub-pixels of every item in its pixel and paints as
  `hqs_paint_run` would: where only opaque colours meet, their mixture once (by the first of them); otherwise its own item with
  coverage `n / (16 - what later items cover)`, rounded as `(u32) (1024 n / left + 0.5)`, in whole numbers.
- The ramp entry is read where Flash reads it, at the pixel's top-left corner: radial and focal ramps from the exact inverse
  (`radial_pos`), linear ramps by the fixed-point walk (`walk_t`). The walk's span start is the one input that depended on the
  rects: `hqs_compose` started a rect, and so a span, where the owners of the 16 sub-pixels change. `hqs_run_x0` finds that place
  from the band's own span ends (the last end, or pixel after an end, left of the pixel where the owners differ on its two sides),
  so every pixel reads the entry it read before. This is why no picture moves; it also keeps the rects' known fault (inside a
  slanted edge the walk starts "up to a few px late", `GRAD_WALK_RECT` comment). Making that Flash's own start is a picture
  change and needs captures; not done.
- A band of a gradient group is never cut across (a pixel needs every span of its row to find its run start): it is cut in y
  only, up to 16 slots; a single row with more goes to the rects (`hqs_band` returns 0, `hqs_bands` falls back to `hqs_compose`).
- Still on rects: bitmaps (the old reason), and groups of more than one item where one is translucent (cxform alpha or a colour's
  alpha not exactly 1), whose coverage the rects compute in doubles. A single translucent or see-through gradient item takes bands.
- Kill switch `SWF_SCAN_GRADIENT_BANDS=0`: the old rects. It is also the A/B of every check below.

What the GPU does more: each band is shaded once per item (a filled shape with an outline: twice), and a linear ramp's pixel runs
three loops over its slots (counts, span starts, owner check) instead of one. A pixel that a rect covered exactly is now inside a
quad that also covers empty pixels (bands discard them). The page timing is the coordinator's.

## Text (item 3)

**The premise does not hold for the measured movie.** `scan_text_20` is not 20 fields standing still: its 20 lines move by up to
1 px a frame, and a third of them turn. Measured on the delivered tree, frames 60 to 100 of a 100-frame build, `HIGH_SCAN=2`:

| movie | scan off | scan on, before | scan on, after |
|---|---|---|---|
| `scan_text_20` (moving, a third turning) | 0.98 M instructions, 480 draws | 17.39 M, 20 draws | **12.46 M** |
| the same lines standing still (`text_still_20`, appendix) | 0.97 M | 2.13 M | 2.51 M |

- Standing text was already kept (`hqs_kept`): 2.1 M against 1.0 M with the scan off. The remainder is what
  a kept run still costs each frame (hashing its path to find it, its vertices, its draw); I did not split it further. What is
  rebuilt every frame is the moving text: every glyph run is scanned again, because the key of the kept text held the exact
  translation of each glyph's slot, the slot's number (new every frame) and each glyph's whole-px offset from the first one.
- New (`hqt_phase_key`, `HIGH_SCAN=2` only): a run whose glyphs are not "advanced" and have their own matrix (`{11, 12}` or the
  slot's: `lqs_glyph_units`) depends on the translation only through `rhe(tx)` and `rhe(ty)` on the quarter-px grid, as
  `hqs_glyph_run` computes them, and its vertices round to whole px in the vertex stage. The key now holds those two numbers in
  the frame of the text's first run, instead of the exact translation, the slot number and the offsets. The 13 lines that only
  translate find their kept pictures again whenever their quarter-px phase repeats (16 phases); the 7 turning ones cannot,
  because every frame gives them a new angle.
- Price: 0.38 M more for standing text (the path is read once more per run). Kill switch `SWF_TEXT_PHASE_KEY=0`.
- `HIGH_SCAN=1` (graded) does not take it.

## Growth: instructions, uploads and calls before and after (75, 150, 300, 600 shapes)

The bench movies come from `make_bench.py` (`w1-high-scan-cost-bench/`, same seed and code, `n` set to 75 to 600, 100 frames).
Native graphics build, `-O2`, Dawn null backend, callgrind over frames 4 to 13. "Before" is the delivered tree with
`SWF_SCAN_GRADIENT_BANDS=0`, which is the master path: a clean `3974aed1` build gave the same 88.9 M for gradient 300 at `=2`.
Instructions are M per frame for the whole program; KB is vertex data per frame. "Writes" counts `wgpuQueueWriteBuffer` calls
per frame: 7.0 everywhere, and 1.8 to 1.9 with `SWF_PARTIAL_UPLOAD=1` (the browser's setting), whose byte count is in the last
column. Draw calls equal the shape count in every row, with 1 pass.

**`HIGH_SCAN=2` (real time):**

| shapes | gradient before: M instr / vertices / KB | gradient after | plain (unchanged) | scan off | after ÷ plain | partial-upload KB, gradient before → after |
|---|---|---|---|---|---|---|
| 75 | 23.50 / 171,269 / 2,678 | **7.24** / 1,966 / 184 | 7.20 / 1,336 / 167 | 6.39 / 49,248 / 536 | 1.006 | — → 169 |
| 150 | 44.43 / 343,340 / 5,367 | **13.66** / 3,941 / 366 | 13.58 / 2,661 / 331 | 11.67 / 97,977 / 1,064 | 1.006 | — → 338 |
| 300 | 88.71 / 684,531 / 10,698 | **27.18** / 7,853 / 725 | 27.02 / 5,293 / 657 | 23.23 / 195,900 / 2,132 | 1.006 | 9,643 → 669 |
| 600 | 186.55 / 1,369,721 / 21,403 | **52.88** / 15,721 / 1,450 | 52.69 / 10,585 / 1,312 | 46.36 / 391,800 / 4,260 | 1.004 | — → 1,338 |

("—": not measured.)

**`HIGH_SCAN=1` (graded builds):**

| shapes | gradient before | gradient after | plain |
|---|---|---|---|
| 75 | 58.05 | **17.55** | 17.48 |
| 150 | 116.17 | **34.99** | 34.86 |
| 300 | 233.20 | **70.16** | 69.90 |
| 600 | 468.23 | **139.68** | 139.28 |

Before, the gradient scenes cost 3.3 to 3.5 times the plain ones at every size (`=2`), and 130 times their vertices. After,
they cost 1.004 to 1.006 times plain at every size, so they grow as plain fills do (×7.3 from 75 to 600 shapes, against ×7.9
before). They still draw 1.5 times the plain movie's vertices, about 9 more per shape, because a band draws one quad per item:
every second shape has a 2 px outline over its gradient fill. Their bytes are 1.1 times plain.

## Browser: which `#ifdef` arms the page takes

The bench pages are built with `-DHIGH_SCAN=2` (`w1-high-scan-cost-report.md`). The browser build has `MSAA_SAMPLES` 4 and is
not `OFFSCREEN_RENDER`. My code is all inside arms that build takes:

- CPU: `#if HIGH_SCAN` (`hqs_bands`, `hqs_band`, `hqs_grad_bands`, `hqt_phase_key`, the key in `hqs_glyphs`). None of it is
  under `__EMSCRIPTEN__`, `OFFSCREEN_RENDER` or `NO_GRAPHICS`. `lowq_scan_opt` returns the default when `getenv` gives nothing,
  so the browser has both switches on.
- Shader strings: the `#if MSAA_SAMPLES != 1 && HIGH_SCAN` arm (`HQS_VS_HEAD`, `HQS_VS_BAND`, `HQS_FS_BAND`, `HQS_RUN_FN`,
  `HQS_WALK`). The other arm defines `HQS_RUN_FN` as empty and `HQS_WALK` as the old `in.v_mip_step`, so a build without the
  scan compiles the same WGSL as before (by construction: the one changed line expands to the old text).
- A browser build without `-DHIGH_SCAN` (the default, `HIGH_SCAN` 0 outside offscreen) runs none of this.

I could not build the browser arm: there is no emscripten here, and no SDL3 for the native windowed build. `gcc -fsyntax-only
-Wall` of `render_webgpu.c` in the offscreen variants (`HIGH_SCAN` 0, 1, 2; `MSAA_SAMPLES` 1 and 4) gives no errors and the same
four warnings as master. The WGSL was compiled by Dawn (Tint) in every native run above, which is the same shader text the browser
gets. The page timings are the coordinator's: `scan_gradient_300`, `scan_moving_300`, `scan_text_20` and `scan_static_20` at
`HIGH_SCAN=2`, as in `gpu-timing-2026-12-25` window 2.

**What the GPU does more**, which only the page can weigh. Each gradient band is shaded once per item; with an outline, that is
twice. A pixel of a linear ramp runs up to three loops over its band's slots (`n` counts, `hqs_run_x0`, `hqs_sig`) instead of
one, and `hqs_run_x0` can repeat up to 64 times where the owners stay the same over many quarter-px steps. Before, the rects
covered exactly the pixels they painted. Now a band's quad covers its row's whole width for each item, and pixels without the
item are discarded. If the page shows the GPU becoming the limit, the first thing to try is to read the run start from a
per-row table that the CPU writes once per band (one more `u32` per slot and row) instead of searching it per pixel.

## Checks

Single tests only, `render_canary.py capture` at `-P 2`, graphics mode, on this box.

| comparison | rows | pictures | trace / image status changes |
|---|---|---|---|
| sweep, `HIGH_SCAN=1`, switches on vs off | 215 | 230 / 230 identical | none |
| sweep, `HIGH_SCAN=2`, switches on vs off | 215 | 230 / 230 identical | none |
| clean `origin/master` (worktree at `3974aed1`) vs patch, `HIGH_SCAN=1` | 83 | 78 / 78 identical | none |
| clean `origin/master` vs patch, `HIGH_SCAN=2` | 83 | 78 / 78 identical | none |
| rest of the render canary list, `HIGH_SCAN=1`, switches on vs off | 149 (138 ran) | 162 / 162 identical | none |
| rest of the render canary list, `HIGH_SCAN=2`, switches on vs off | 149 (138 ran) | 162 / 162 identical | none |
| `avm1/hittest_morph_input` (named by the brief, not in the sweep), both modes | 1 | no picture; trace pass in all four legs | none |

- **Sweep** (215 rows: 131 `regression/`, 35 `visual/`, 24 `from_shumway/`, 20 `avm2/`, 5 `avm1/`): every gradient row the
  brief names (`regression/avm*_gradient*`, `*_morph_*`, `visual/simple_shapes/gradients/*`, `from_shumway/acid/acid-gradient*`,
  `avm1/movieclip_*gradient*`), plus the text, mask, bitmap and HIGH-quality rows of those suites and the canary list's rows
  among them. The 83-row subset used for the clean-master legs is the gradient, morph, text and regression part of it. The "off" legs set
  `SWF_SCAN_GRADIENT_BANDS=0` (sweep) and also `SWF_TEXT_PHASE_KEY=0` (canary list), which is the master path. The one red row of
  the sweep, `regression/avm2_gradient_focal_steps` (trace `output_mismatch`), is red in both legs and on master (its own known
  failure, not this patch's).
- **The rest of the render canary list** (`ruffle-tests/render_canary_tests.txt`, 338 rows; the 149 that are not in the sweep):
  the same A/B at both modes. 11 of the 149 are in suites that are not mirrored on this box (`fonts/`, `text/`, `swf/`,
  `stage3d/`, `import_assets/`, `from_gnash/misc-ming.all/`; for example `from_gnash/misc-ming.all/morph_test1`). They are
  `NO_RESULT` in both legs, and CI covers them. 23 rows have a red image status (filters, stage3d, device fonts, the shumway
  text acids). They are red with the switches on and off alike, with identical pictures.
- **Over many frames**: on the bench movies, pictures at frames 20, 40, 60, 80 and 99 are identical with the switches on and
  off: `scan_gradient_300` at `=1` and `=2`, `scan_text_20` at `=2`. Also at the 13th frame for 75, 300 and 600 shapes.
- **Per-test table** (the 83 rows, clean master vs patch): appendix B. Every row has the same trace status, image status and
  PNG md5 before and after at both modes.

How sure the "no row moves" claim is: the linear walk's start is recomputed in the shader by `hqs_run_x0`. Where the CPU's
rect boundaries and that search could differ, a linear ramp pixel could read the next entry (one level of the ramp). In 230
pictures at two modes and the bench frames, no pixel differed. The search gives up after 64 steps and then uses where it
stopped; a band whose owners stay the same for more than 64 boundaries left of a pixel (a very wide gradient band crossed by many
spans that do not change the owners) is the case to watch.

## EXPECTED-FLIP LEDGER

| test | trace | pixels |
|---|---|---|
| (none) | no change, any mode, any category | no change at `HIGH_SCAN` 1 (graded), byte for byte |

CI: `mode=graphics`, `categories=full`: the gradient rows of `visual/simple_shapes/gradients/*` are in the misc group, which
`all` leaves out. There is no change to
the recompiler, AVM2 or no-graphics code, so no `no-graphics` leg is needed beyond the final grading run. `images=false` is
enough for the trace axis. A pixel regression would show only with `images=true`: the patch changes how gradient pixels are
drawn, so one `images=true` run on the gradient rows (or the canary list) is the strongest check if the coordinator has a
slot for it.

## Not finished, and how to finish it

- **Page timings** (the target is stated in milliseconds): only on a real GPU in the browser. The coordinator builds the bench
  pages with `-DHIGH_SCAN=2` and times them as in window 2. Expected: gradients near `scan_moving_300`'s 5.4 ms, unless the
  fragment work above shows on the GPU.
- **Text at 0.4 ms**: not reachable for `scan_text_20` as it is (7 lines turn every frame). A still-text page
  (`text_still_20`, appendix) would show that the existing cache already does this; that needs a page build.
- **`HIGH_SCAN=1` text numbers**: not re-measured. The phase key is off there by design.

## Refuted

- "20 fields that stand still": `scan_text_20` moves every line every frame (`make_bench.py`: `vx`, `vy` in ±1 px, `w` turning
  for every third line).
- "Time spent waiting in the browser's WebGPU calls (many small writes or draws)": the gradient movie makes the same calls as
  the plain one. Only its bytes are larger, 16 times (10.7 MB a frame).

## New unclaimed leads

- **Run start from a CPU table** (if the page shows GPU time): above, under "Browser".
- **Translucent multi-item gradient groups** still take the rects. Moving them to bands needs the rects' double-precision
  coverage (`left` computed from fractional `A`) in the shader. Not done; none of the bench movies has them.
- **Bitmaps** on the bands: the same per-item scheme would apply. Their texel read is already in the fragment stage, but bitmaps
  keep their mip and smoothing paths, so this was not tried.
- **Flash's own walk start** for linear ramps inside slanted edges (the `GRAD_WALK_RECT` fault, "up to a few px late") is now one
  function, `hqs_run_x0`. Fixing it there would be a picture change that needs FP32 captures.

## LOCAL ORACLE REQUESTS

none

## Appendix A: the still-text movie

`text_still_20` is `scan_text_20` with every line standing at its frame-0 place (same seed, same lines), from `make_bench.py`:

```python
def text_still(frames=100, n=20):
    rng = random.Random(35)
    t = m.tag(9, b'\xff\xff\xff') + m.font(1, rng) + b''.join(m.line(c + 2, 1, rng, 12 + c, 62, 24) for c in range(n))
    obj = [(rng.uniform(10, 300), rng.uniform(40, 440), rng.uniform(-1, 1), rng.uniform(-1, 1),
            rng.uniform(-0.02, 0.02) if i % 3 == 0 else 0.0) for i in range(n)]
    for i, (x, y, vx, vy, w) in enumerate(obj):
        t += m.tag(26, b'\x06' + m.struct.pack('<HH', i + 1, i + 2) + m.matrix(round(x * 20), round(y * 20), 0.0))
    t += m.tag(1, b'') * frames
    return m.swf(t, frames)
```

## Appendix B: per-test table, clean `origin/master` vs patch (same box)

`png md5` shows the first 8 hex digits, which are the same before and after. "-" means the row has no picture comparison. The two modes really differ: 12 of the 64 rows with pictures
have a different md5 at `=2` than at `=1`, on master and with the patch alike.

| test | trace before / after | image before / after (HIGH_SCAN=1) | png md5 =1 before = after | png md5 =2 before = after |
|---|---|---|---|---|
| avm1/movieclip_begin_gradient_fill | pass | pass | cd61e88d | cd61e88d |
| avm1/movieclip_line_gradient_style | pass | pass | 2bc71e46 | 2bc71e46 |
| avm2/gradient_bevel_filter | pass | - | - | - |
| avm2/gradient_glow_filter | pass | - | - | - |
| avm2/gradient_values_readback | pass | - | - | - |
| avm2/graphics_gradients | pass | pass | da879841 | da879841 |
| avm2/graphics_gradients_nulls | pass | pass | d890541f | d890541f |
| from_shumway/acid/acid-bitmap-draw_quality_high | pass | pass | 4a22a33a | 4a22a33a |
| from_shumway/acid/acid-gradient | pass | fail | f627ed21 | f627ed21 |
| from_shumway/acid/acid-gradient-0 | pass | fail | 035a2c4d | 035a2c4d |
| from_shumway/acid/acid-gradient-1 | pass | pass | 915d382d | 915d382d |
| from_shumway/acid/acid-gradient-2 | pass | pass | f7e8efd8 | f7e8efd8 |
| from_shumway/acid/acid-morph | pass | pass | ec6438a4 | 7462571b |
| from_shumway/acid/acid-shapes | pass | pass | 2e0da9d8 | 18c924d5 |
| from_shumway/timeline/timeline_as2_5 | pass | pass,pass,pass,pass,pass,pass,pass | f64acaf8,701f5594,fb6ce81f,57f51b02,ec5f6d32,f0cbb316,a26d0148 | f64acaf8,701f5594,fb6ce81f,57f51b02,ec5f6d32,f0cbb316,a26d0148 |
| from_shumway/timeline/timeline_loop | pass | pass,pass,pass,pass,pass,pass,pass | 14bea7a4,b31a2e38,14bea7a4,b31a2e38,14bea7a4,c9f5b86e,b31a2e38 | 14bea7a4,1298cf41,14bea7a4,1298cf41,14bea7a4,c2e13056,1298cf41 |
| regression/avm1_attach_bitmap_high | pass | pass | 427e871a | 427e871a |
| regression/avm1_child_shapes_high | pass | pass | 0c3d94d6 | a6eccc45 |
| regression/avm1_gradient_after_bitmap_high | pass | - | - | - |
| regression/avm1_gradient_after_bitmap_low | pass | - | - | - |
| regression/avm1_loaded_image_high | pass | pass | 7745f56b | 7745f56b |
| regression/avm1_mask_edges_high | pass | pass | 158dd6c4 | 158dd6c4 |
| regression/avm1_morph_gradient_spread_high | pass | - | - | - |
| regression/avm1_morph_gradient_spread_low | pass | - | - | - |
| regression/avm1_morph_instances_ratio | pass | pass | 760a72d1 | 760a72d1 |
| regression/avm1_morph_masks_high | pass | pass | d3a4125b | d3a4125b |
| regression/avm1_morph_masks_low | pass | pass | 25d16a83 | 25d16a83 |
| regression/avm1_morph_paints_high | pass | pass | 10a3a9b2 | 3bab36fe |
| regression/avm1_morph_paints_low | pass | pass | 55c986eb | 55c986eb |
| regression/avm1_morph_shapes_high | pass | pass | 9fef72e4 | 9fef72e4 |
| regression/avm1_morph_shapes_low | pass | pass | 6338bbc2 | 6338bbc2 |
| regression/avm1_morph_ties_high | pass | pass | 980217f5 | 980217f5 |
| regression/avm1_morph_ties_low | pass | pass | 5aa21886 | 5aa21886 |
| regression/avm1_parent_child_morph | pass | pass | ac67a59f | ac67a59f |
| regression/avm1_stroke_turned_curves | pass | pass | 060ae097 | 93b1169d |
| regression/avm1_stroke_turned_hinting | pass | pass | f76404d1 | f76404d1 |
| regression/avm1_turned_gradient_ties | pass | pass | 4be2e846 | 4be2e846 |
| regression/avm1_turned_widths_high | pass | pass | 32e36b07 | 8110b1bb |
| regression/avm2_applyfilter_gradient_opaque | pass | - | - | - |
| regression/avm2_arc_joins_high | pass | pass | 97beb16d | 97beb16d |
| regression/avm2_bitmap_objects_high | pass | pass | 18a26d39 | 2158673a |
| regression/avm2_child_shapes_high | pass | pass | 0c3d94d6 | eceab4f8 |
| regression/avm2_draw_translucent_gradient | pass | pass | 039bafd3 | 039bafd3 |
| regression/avm2_edittext_selection_cxform | pass | pass | eba25c91 | eba25c91 |
| regression/avm2_gradient_after_bitmap_high | pass | - | - | - |
| regression/avm2_gradient_after_bitmap_low | pass | - | - | - |
| regression/avm2_gradient_focal_steps | output_mismatch | - | - | - |
| regression/avm2_gradient_radial_spread | pass | - | - | - |
| regression/avm2_gradient_spread_ties | pass | - | - | - |
| regression/avm2_gradient_ties | pass | - | - | - |
| regression/avm2_gradient_wide_ties | pass | - | - | - |
| regression/avm2_mask_edges_high | pass | pass | c26f2162 | c26f2162 |
| regression/avm2_minified_bitmap_high | pass | pass | 2eda5088 | 2eda5088 |
| regression/avm2_minified_bitmap_timeline_high | pass | pass | 8e18984b | 8e18984b |
| regression/avm2_morph | pass | pass | cefc0c98 | cefc0c98 |
| regression/avm2_morph_gradient_spread_high | pass | - | - | - |
| regression/avm2_morph_gradient_spread_low | pass | - | - | - |
| regression/avm2_morph_paints_high | pass | pass | 62310b29 | 1e21c1e9 |
| regression/avm2_morph_paints_low | pass | pass | bc29e359 | bc29e359 |
| regression/avm2_text_high | pass | pass | 999c3c06 | 6c08182e |
| regression/avm2_timeline_gradients | pass | pass | 3b3bc6b3 | 3b3bc6b3 |
| regression/avm2_timeline_stroke_gradient | pass | pass | 8ab83dc0 | 8ab83dc0 |
| regression/avm2_turned_bitmap_high | pass | pass | f24ee037 | f24ee037 |
| regression/avm2_turned_container | pass | - | - | - |
| regression/avm2_turned_gradient_ties | pass | pass | abce18cb | abce18cb |
| regression/avm2_turned_layers_high | pass | pass | 5d0ae3bc | 5d0ae3bc |
| regression/avm2_turned_more_high | pass | pass | 3bc1bb3b | 3bc1bb3b |
| regression/avm2_turned_paint | pass | pass | 1a0863dd | 1a0863dd |
| regression/avm2_turned_query | pass | - | - | - |
| regression/avm2_turned_text | pass | pass | 79ed3728 | 264ecacc |
| regression/avm2_turned_vary_high | pass | pass | 19a90ad4 | 19a90ad4 |
| regression/lowq_gradient_orient_probe | pass | pass | f3b4a1f9 | f3b4a1f9 |
| visual/cache_as_bitmap/edittext_selection | pass | pass,fail,pass | c7b79893,cf637056,bd9830c7 | c7b79893,cf637056,bd9830c7 |
| visual/edittext/edittext_selection_font_size | pass | pass | bbb8299f | bbb8299f |
| visual/gradient_issue_9892 | pass | pass | cb368e80 | cb368e80 |
| visual/gradient_nonsequential_ratios | pass | pass | 1c2ea8c1 | 1c2ea8c1 |
| visual/gradient_radial_same_ratios | pass | pass | f0abcc79 | f0abcc79 |
| visual/gradient_same_ratios | pass | pass | 16c9fd76 | 16c9fd76 |
| visual/simple_shapes/gradients/focal_radial | pass | pass | b025d4b1 | b025d4b1 |
| visual/simple_shapes/gradients/gradients | pass | pass | 808e5800 | 808e5800 |
| visual/simple_shapes/gradients/radial | pass | pass | 9aabd48a | 9aabd48a |
| visual/simple_shapes/gradients/reflect | pass | pass | c2ccdd37 | c2ccdd37 |
| visual/simple_shapes/gradients/repeat | pass | pass | af873482 | af873482 |
