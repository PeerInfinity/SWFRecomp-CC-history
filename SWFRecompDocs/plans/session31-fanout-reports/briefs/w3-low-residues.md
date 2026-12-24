**LOW-quality rows whose expected image is Flash pixel for pixel, and which we still miss (IMPLEMENTATION).**

Read `w3-local-oracles/pixel-provenance/README.md` first. On 2026-12-23 the coordinator captured every failing image test in Flash Player 32. The rows marked EXACT have a golden that IS Flash, so each miss is a real gap. LOW has one
sample per pixel: a wrong pixel is a wrong edge position, a wrong tie or a wrong shape, never anti-aliasing. Measured on those rows (pixels; "tie" = Flash's colour is found in one of our 8 neighbours):

| test | wrong px | shape of the miss |
|---|---|---|
| `visual/drawing_api/cursor` | 1 | one missing pixel at (99, 100) |
| gnash `misc-ming.all/morph_test1` frames 2 to 6 | 16 | all in the text line, all ties |
| `avm2/displayobject_mask` | 19 | all ties; one 10 px horizontal run at y 10, x from 45, which we paint and Flash does not |
| `avm2/mouse_pick_dobj_mask` (`_non_interactive_` is its twin) | 34 | all ties; the same 10 px run |
| `visual/cache_as_bitmap/nested_rotation` | 35 | all ties, scattered on a rotated cached subtree |
| `avm2/graphics_simple_shapes` | 58 | all ties, runs up to 10 px |
| `avm2/displayobject_scrollrect` | 73 | all ties, scattered |
| `avm2/graphics_bad_direct_commands` | 91 | all ties, one 42 px run |
| `avm2/graphics_draw_path` | 96 | 90 ties |
| `visual/simple_shapes/overlaps` | 266 | all ties, scattered |
| `visual/opaque_background` | 974 | whole border lines, up to 217 px across and 272 px down |
| `visual/simple_shapes/layers` | 1,080 | whole vertical lines, up to 163 px |
| `from_shumway/acid/acid-stroke-0` | 1,089 | 1,041 ties |
| `visual/drawing_api/drawing_order` | 1,506 | whole border lines of a 3 px rect stroke: s28 measured Flash's as 2 px narrower |

Work from the small ones up. Whole-line misses are one rule each and probably shared: which stroke or fill edge, at which sub-pixel phase, with which width and nesting. **State a rule before you fit a constant**, and test it on every row above plus the LOW
rows that pass. After those, if time allows: `visual/simple_shapes/heavy_tesselation`, `avm2/graphics_gradients` (889 px, mostly 1 level; 114 ties), `visual/drawing_api/gradient_focal_point`, the `visual/blend_modes/*` rows with an EXACT
golden, `from_shumway/acid/acid-text-4` and `acid-large` (diagnose only).

Prior work, all in the history repo: `session28-fanout-reports/lowq-corner-rule-report.md`, `session29-fanout-reports/` (`w1-lowq-next`, `w2-lowq-tsnap`), `session30-fanout-reports/w2-lowq-land-report.md` (its leads list), `w1-lowq-pixels-report.md`
(this session; its item 6 was corrected in `w1-local-oracles/w1-lowq-pixels/VERDICTS.md`). `NO_GO_REGISTER.md` §1b lists what was measured and refused: a verdict there may be re-tested, but say why.

The gate is hard: every LOW comparison in the corpus (about 370) and the LOW `regression/` fixtures, 0 pass-to-fail against a Flash golden; list every row that moves away from Flash. `662097b28` changed the HIGH arm of the same code: HIGH must stay
byte-identical. A sibling slot, `w3-high-residues`, owns HIGH.

Code baseline: SWFRecomp-CC master `e0f9142bf` or later. Your pixels are graded by an `images=true`, `categories=full` run. The CI renders of every failing row are on the branch `ruffle-image-results` of SWFRecomp-CC.
