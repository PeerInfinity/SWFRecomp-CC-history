**Pixels: LOW residues and the drifted acid goldens (M; diagnosis + measured prototypes).**

Read playbook §28 and §29 (models, NO-GOs), `session30-fanout-reports/w2-lowq-land-report.md`, `w2b-lowq-text-report.md`,
`w2b-stroke-timeline-report.md`, and memory-of-record paragraph "Flash render models" in `BRIEFS_COMMON.md`. Baseline list:
`s31-baseline-pixel-failing.txt`. **Prove CI fidelity on one row first** (your before render == CI's PNG on `origin/ruffle-image-results`).
Grade only against FP32 goldens or `flash_fixes` rows, never a Ruffle-made golden.
1. **`text/style_changes_in_html` field 5** uses WORLD y while the other fields keep LOCAL y (+904 vs FP32). Refuted switches: font kind, HTML, zones.
   Candidates: parent offset, autoSize, run sharing, leading. Diff the fields' DefineEditText records first; then one probe SWF as an oracle request.
2. **The LOW glyph chord rule** (recompiler, M): Flash flattens small LOW glyphs to coarser chords; s30 left the measurement in
   `w1-lowq-residues-report.md`. Includes the `morph_test1` xtrace residue after the 3rd glyph (198 ch on frames 2–6) and `place_object_test`.
3. **HIGH rows whose goldens are now FP32-exact** (upstream re-baked them in December; the coordinator checked each against FP32, see
   `pre-launch-oracles/upstream-images-fp32/`). These are the best flip candidates of the slot, so do them FIRST. Failing at the baseline run `51429328803`:
   `from_shumway/acid/acid-scale` (excess only 44), `visual/cache_as_bitmap/drawing_api` (excess 79), `from_shumway/acid/acid-image` (724),
   `visual/cache_as_bitmap/avm2_button` (1310), and new rows `visual/drawing_api/lines_in_open_fill`, `visual/filters/color_matrix_transparent`,
   `visual/mask_far_translation`. Locate each residue (diff map, owner), fix what is geometry or a rule, and price the rest.
   Not yours: `visual/{avm1_beginfill_undefined,avm2_fill_u32max}` (w1-bitmap-filters) and the 8 AIR comparisons of `visual/edittext/edittext_selection_color`.
4. `scroll_rect_scaled` and `acid-small` (the timeline flatten made them slightly worse).
NO-GO, do not reopen: Flash-exact HIGH AA, convex stroke excess, FlashType text, pen-y per font kind. Never `MSAA_SAMPLES` as a literal 4.
Deliver `w1-lowq-pixels-prototype.patch` with a before/after channel table vs FP32 and the status ledger over all LOW rows with a Flash golden.
