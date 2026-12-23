**AVM2 lifecycle: SWF ≤ 9 goto in display-event handlers, Loader content root, frame-script cleanup, plus the AVM2 `ruffle_matched` pool (M; IMPLEMENTATION for part A, measured prototypes for part B).**

You deliver a LANDABLE patch for part A: follow the **Wave-2 additional rules** in `BRIEFS_COMMON.md` too; deliver `w1-avm2-lifecycle.patch`
(put any part-B rule that is measured with 0 losses in the same patch, one section per rule in the report).

**Part A, new rows** (exact list: `wave1-new-failing.txt`):
- `avm2/swf_9_goto_in_added_handler`, `_added_handler_order`, `_added_to_stage_handler`, `_frame_constructed_handler` (all rm: Ruffle
  fails them too, the goldens are Flash) and their passing siblings `_enter_frame_`, `_exit_frame_`, `_removed_from_stage_`. The s30
  rules R1/R2 (SWF ≤ 9 goto cleanup/construct, `w2-rm-avm2-land-report.md`, function `run_goto` in `avm2_display.c`) are the base.
- `timeline/frame_script_cleanup_replace_then_goto` (one missing `A frame1b`) and its passing siblings
  `frame_script_cleanup_{register_before_super,remove_readd}`, `swf_9_frame_script_goto_later_clip`.
- `avm2/loader_image_root` (12 lines): a loaded image's `root` is itself and its `loaderInfo` is the Loader's `contentLoaderInfo`.
- `avm2/loader_applicationDomain` and `avm2/swz` print nothing: a known missing feature (`ruffle-tests/policy/ACCEPTED_DIFFS.md` Category 13):
  `Loader.loadBytes` of a signed `.swz` must unwrap the CMS wrapper and load the inner Flex SWF as a recompiled child movie. The goldens are Flash
  (the FP32 #2046 in our capture is only an expired certificate). Price it, and implement it only if it turns out M or less.
- `avm2/goto_*isplaying`, `enter_frame_non_display_dispatcher`, `timer_*`: keep passing.

**Part B, the AVM2 rm pool.** Re-run every AVM2-VM rm row in `s31-baseline-trace-rm.txt` and re-price it (previous table:
`session30-fanout-reports/w1-rm-avm2-report.md`; buckets in register §1a "w1b priced"). Prototype the S rules. **L1′ loader timing is
HELD** (no gradeable FP32 capture): do not fund it. Never replicate a crash or hang.
Siblings: w1-avm2-transform owns transform setters/getters and matrix storage; w1-avm2-classes owns enum strings and value classes.
