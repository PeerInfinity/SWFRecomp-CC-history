**Pixels: LOW residues and the drifted acid goldens (M; diagnosis + measured prototypes).**

Read playbook §28 and §29 (models, NO-GOs), `session30-fanout-reports/w2-lowq-land-report.md`, `w2b-lowq-text-report.md`,
`w2b-stroke-timeline-report.md`, and memory-of-record paragraph "Flash render models" in `BRIEFS_COMMON.md`. Baseline list:
`s31-baseline-pixel-failing.txt`. **Prove CI fidelity on one row first** (your before render == CI's PNG on `origin/ruffle-image-results`).
Grade only against FP32 goldens or `flash_fixes` rows, never a Ruffle-made golden.
1. **`text/style_changes_in_html` field 5** uses WORLD y while the other fields keep LOCAL y (+904 vs FP32). Refuted switches: font kind, HTML, zones.
   Candidates: parent offset, autoSize, run sharing, leading. Diff the fields' DefineEditText records first; then one probe SWF as an oracle request.
2. **The LOW glyph chord rule** (recompiler, M): Flash flattens small LOW glyphs to coarser chords; s30 left the measurement in
   `w1-lowq-residues-report.md`. Includes the `morph_test1` xtrace residue after the 3rd glyph (198 ch on frames 2–6) and `place_object_test`.
3. **Drifted goldens**: `acid-{bitmap-fill-2,child,clip-3,gc,image,scale}`, `bitmapdata-clone`, `visual/cache_as_bitmap/{drawing_api,avm2_button}`,
   `visual/gradient_nonsequential_ratios`, `avm2/{away3d_advanced_shallow_water_demo,pixelbender_dithering}` changed upstream. The coordinator re-captures them
   with FP32; you: for each one that now FAILS, locate our residue against the NEW golden (diff map, owner), as upstream moved several to Flash references.
4. `scroll_rect_scaled`, `acid-small` (timeline flatten made them slightly worse), and new failing image comparisons of the 155 new rows
   (`visual/{drawing_api/lines_in_open_fill,mask_far_translation,edittext/edittext_selection_color,filters/color_matrix_transparent,video/vp6_inter_frames}`).
NO-GO, do not reopen: Flash-exact HIGH AA, convex stroke excess, FlashType text, pen-y per font kind. Never `MSAA_SAMPLES` as a literal 4.
Deliver `w1-lowq-pixels-prototype.patch` with a before/after channel table vs FP32 and the status ledger over all LOW rows with a Flash golden.
