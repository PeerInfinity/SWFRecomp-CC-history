**Outlines and blurs in a scaled window (IMPLEMENTATION, fidelity).**

A test with a larger viewport draws the stage scaled. Three things there do not follow Flash: the width of an outline, the size of a blur, and the place of both (`visual/filters/blur_scales_with_screen`; `w1-pixel-tail-report.md`, "Not finished").
1. Read the capture `wave-2-captures/scaled_strokes/` (request 1 of `w1-pixel-tail`; quality LOW, three window sizes, a 20 px outline under eight scales, plain, cached and blurred). Nobody has analysed it. Its window was resized just before the grab: if a number looks as if that mattered, ask for the run with the final size from the start.
2. Fit the rule offline first, on part of the cells, and test it on the rest. Then implement it.
3. The rows `visual/filters/*_scales_with_screen`: two of their goldens are known not to be Flash's (`drop_shadow_scales_with_screen`, `displacement_map_scales_with_screen`; see the ledger). Ours equals Flash on Linux there: do not move ours toward those goldens.
Headline rows: every row whose `test.toml` sets `viewport_dimensions` or a scale factor, and every `visual/filters/*` row.
Siblings: `w1-clip-masks` moves `scrollRect` and turned masks in `tag.c`; `w1-high-scan-cost` moves the scan in `render_webgpu.c`. Keep out of both.
