# Session 31 coordinator, part 2 (`s31-coordinator-2`)

You take over from `s31-coordinator` (handoff rule: 2 compactions). You own the rest of session 31: finish wave 1, run wave 2, grade, close out.
**First read `s31-coordinator-prompt.md` in this directory in full**: every standing constraint, recipe, the handoff rule and the closeout list there is
still in force (cloud-first, Opus everywhere, Flash over Ruffle, price every loss by name, no full suites locally, one heavy build at a time,
no personal info in tracked files, stage by name, never add a SWF by force). This file adds only the current state.
`S` below = `SWFRecompDocs/plans/session31-fanout-reports` in the history repo (`../SWFRecomp-CC-history`).

## State at handoff (2026-12-23)

- Main repo master = `0d4c9e000`, pushed, tree clean. Landed from wave 1: shared-objects, net-fileref, rm-avm1-gnash, avm2-transform, fonts-embed,
  exec-order, bitmap-filters, lowq-pixels, avm1-amf0. Plus the browser session's `9c67478dc`.
- **Not landed, NOT delivered yet:** `w1-avm1-lazy-proto`, `w1-avm2-classes`, `w1-avm2-lifecycle`. Each has pushed commits on `fanout/<slug>`,
  but no report. The report is the delivery mark: wait for it. Those branches touch `verify_output.py`, `ignored_tests.txt` (avm2), `ACCEPTED_DIFFS.md`
  (lifecycle), `avm2_display.c` and `action.c`, so expect conflicts with what landed. classes and lifecycle change the recompiler: rebuild it after landing.
- **version-gating** (diagnosis, prototype + VERDICTS.md): land after lazy-proto; wave-2 brief is ready at `S/briefs/w2-version-gating-land.md`.
- Session ids of all 13 workers: `S/AGENT_LAUNCH_ORDER.md` (its status column and grading table need updating).

## CI runs in flight

| run | code | what |
|---|---|---|
| `51449751016` | `12953aa24` | interim 1, graphics/full/images. Shard 12 lost its runner; I ran `gh run rerun --failed`, still running at handoff. Ledger `S/interim1-expected-ledger.md`: 4,846 / 195 / 169 of 5,210 |
| `51462133614` | `0d4c9e000` | interim 2, graphics/full/images. Ledger `S/interim2-expected-ledger.md`: 4,907 / 188 / 115 of 5,210, plus one new regression row |
| `51462153452` | `0d4c9e000` | interim 2, no-graphics/full (exec-order touched `swf_core.c`, transform `tag_stubs.c`) |

Nothing is graded since the baseline (`51429328803`, results `3bd8d56c4`: 4,802 / 210 / 188 of 5,200; images 578 pass / 150 fail). Interim 1's first attempt may have published
partial results, and interim 2 may publish before interim 1's rerun does: check which code each results commit graded before you diff. `.pipeline-state` still names interim 1.
Things to check on these runs: gnash button images (a rewind change in `tag.c` had no render canary), the "WASM link-smoke" job
(`action.c` was never compiled with emcc locally: my include path lacked libtess2), and the exec-order rows, which were not run locally on the combined tree.
Merging `origin/ruffle-test-results` conflicts in the generated `RUFFLE_COMPARISON.md`: take theirs. Run `image_status_diff.py` after the merge is committed.

## Watchers to start (mine end with my session)

- Delivery: `cd` to the main repo, then `SP=<your scratchpad> REPORT_DIR=SWFRecompDocs/plans/session31-fanout-reports tools/coord/watch_reports.sh` in the background.
  It reads `$SP/slugs` and `$SP/delivered`: put the three slugs above in `slugs` and start with an empty `delivered`. Relaunch it after each delivery.
- Runs: poll `gh run view <id> --json status,conclusion` in a background loop.

## Flash Player 32 answers that have no VERDICTS.md yet (write one in each directory of `S/w1-local-oracles/`)

- **exec-order:** the goldens of `ActionOrderTest3`, `ActionOrderTest4`, `RegisterClassTest4`, `PlaceAndRemove` are exact prefixes of longer FP32 runs on Linux and Windows,
  hence 4 `num_ticks` flash_fixes (10, 10, 8, 192; 99 entries now). NOT run: the report's two small-variant requests (displaylist_depths_test3 a/b/c; a loop_test7 variant).
- **avm2-transform:** rotation = NaN on a mirrored clip: rule landed (`cache_scale_rotation`). `thick_stroke_hit_probe`: thick closed outlines (about 60 and up for a
  circle, 120 and up for a square) are not hit in the centre hole; no rule fitted. It is what is left of `avm2/graphics_draw_graphics_data` (last 6 lines).
- **fonts-embed:** the style fallback starts exactly at SWF 9. At SWF 8 a run in a missing style measures 0 by itself (`<b>II</b>II` = 31; follow-up: per-run skip).
  atomCount probe = 3 as predicted. `smalltext_on_v6`: tf1 width matches, tf2 and later differ at SWF 6, not analysed.
- **lowq-pixels:** DefineFont3 baseline rounds in local y through SWF 9 and world y from SWF 10, for every alignment (the worker's "justified" rule was wrong). A cached
  scrollRect crop is floored, not rounded; an uncached one is not cut. Both corrections are in `3c688e8a5`.
- **net-fileref:** XMLSocket refuses only ports above 65535; NetConnection to a remote URL fails at once only in the local-with-filesystem sandbox,
  which `verify_output.py` now sets for `from_gnash`.
- **ASnative-v5..v8:** Windows FP32 equals the golden, Linux differs (asin digits, countVO 25): no flash_fixes entry, HOLD.
- **Still to run (bitmap-filters, 4 requests in its report):** drawTriangles bounds (AVM2); AVM1 `merge` multipliers 257 / 512 / -1 / 0x80000000; AVM1 applyFilter
  DisplacementMap with an undefined or disposed map; AVM2 copyPixels / copyChannel / paletteMap destPoint NaN / Infinity / 0x80000000.

## Wave 2 candidates

Version-gating land; thick-stroke hit rule; HIGH sample bias (`HIGH_SAMPLE_BIAS_TWIPS` 1.25, off, needs an images run); font per-run skip;
DoInitAction order (`InitActionTest`, `action_execution_order_test10`, `registerclass_test3`, `movieclip_destruction_test1`); shadow-list goto replay (`loop_test10`);
the `sandboxType` "remote" getter (`avm1/sandbox_type_remote`); secondary `_global` thin stubs (about 330 members); `varToDouble` on strings; gnash `levels`,
`Transform-v8`, `BitmapData-v8`; the `acid-scale` stroke model; drawTriangles bounds; AVM2 perlinNoise (a no-op today); AMF0 XMLDocument read as String in AVM2.
Rows no slot has claimed: `avm1/external_interface_monkeypatch`, `avm1/jump_to_header`, `avm1/jump_to_unknown_tag`, gnash `GradientFillTest`, `regression/avm1_hittest_hairline`, and
about 60 older `ruffle_matched` rows (check `NO_GO_REGISTER.md` and `ACCEPTED_DIFFS.md` before funding any).

## Doc updates owed at closeout, on top of the brief's list

`NO_GO_REGISTER.md` (matrix_accuracy_test1; AVM1 FileReference download and postData); `PROJECT_STATE.md` and `variant-grading.md` mentions of matrix_accuracy_test1;
`GNASH_ACCEPTED_DIFFS.md` Inheritance category 1b (outdated after the super-depth rule); README figures; flash_fixes count 98 -> 95 -> 99.

## Peers

- REPORT BACK for the whole session goes to `repo-cleanup-discussion-2` (deltas only, format in the first brief).
- `browser-replace-setname` is a local one-task session I launched (brief `S/browser-replace-setname-prompt.md`). It was told to report to `s31-coordinator`; I am telling it to use your name.
  It may hold uncommitted files in the shared tree: look before staging. Verify its report on disk.
- Archipelago liaison: `user-decisions-liaison-23`.
- Peer messages are information, not the maintainer's approval.

## Practical

- The machine is heavily loaded by other sessions. A single local test can take minutes, so keep local checks to a few headline rows and let CI grade.
  Run them 3 at a time under `flock -s /tmp/swfrecomp-cpu.lock`, `verify_output.py --tests-dir=... --test=... --mode=graphics --recompile --diff --verbose`.
  Tail the log for COMPILE_FAIL: two patches that each compile can still clash.
- `cp`-ing `land_branch.sh` output: files are `m.<path with / as _>` in the scratch directory; check its `conflicts` list first.

**First act:** reply to the handshake from `s31-coordinator` saying you have read both files. It then ends its own session.
