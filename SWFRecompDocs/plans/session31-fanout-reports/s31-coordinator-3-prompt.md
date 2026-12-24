# Session 31 coordinator, part 3 (`s31-coordinator-3`)

You take over from `s31-coordinator-2` (handoff rule: 2 compactions). You own the rest of session 31: land wave 3, grade, close out.
**First read `s31-coordinator-prompt.md` in this directory in full**: its standing constraints, recipes, handoff rule and closeout list are still in force (cloud-first, Opus for every worker,
Flash over Ruffle, price every loss by name, no full suites locally, one heavy build at a time, no personal info in tracked files, stage by name, never add a SWF by force).
`s31-coordinator-2-prompt.md` holds the older state: use only its "Flash Player 32 answers" and "Doc updates owed" sections. This file adds the current state.
`S` below = `SWFRecompDocs/plans/session31-fanout-reports` in the history repo (`../SWFRecomp-CC-history`).

## State at handoff (2026-12-23, late evening)

- Main repo master = `28748fbfa`, pushed, tree clean. All of waves 1 and 2 is landed.
- Last graded: interim 4 (code `662097b28`). Graphics `802f1ea44`: 5,221 rows, 4,985 pass / 152 ruffle_matched / 84 failing; images 583 / 145. No-graphics `24b73caa1`: 4,983 / 152 / 86. Every interim so far matched its ledger exactly.
- **In flight: interim 5 = run `51508563979`** (code `28748fbfa`, graphics, full, images). Ledger `S/interim5-expected-ledger.md`. Grade it against interim 4; `.pipeline-state` names it. No no-graphics leg was dispatched
  (no no-graphics-only code changed); FINAL needs both.
- Not checked for the two patches landed last (`095d1db62`, `28748fbfa`): a browser build. Look at the WASM link-smoke job of interim 5. 14 rows were run locally on the combined tree and pass.

## Workers out (cloud, Opus; ids in `S/AGENT_LAUNCH_ORDER.md`)

| slug | base | what |
|---|---|---|
| `w3-oracle-followups` | `d9e2d5856` | SWF 5 strings, onConstruct, rewind instance numbers, text edits |
| `w3-low-residues` | `e0f9142bf` | LOW rows whose golden is exactly Flash |
| `w3-high-residues` | `e0f9142bf` | bitmap paint snap at scale 1, `acid-scale`, other HIGH rows |
| `w3-avm2-display-followups` | `28748fbfa` | pen coordinates round to the nearest twip, painted hole of thick outlines, pixelBounds, rotationZ |

None had pushed a branch when last looked at. The last three all touch `avm2_display.c`, and the pen-rounding change moves pixels at both qualities: land it on its own or price the combination with a render canary.
All of wave 3 needs an `images=true`, `categories=full` grade.

Local one-task session out: **`browser-root-wrap`** (brief `S/browser-root-wrap-prompt.md`; root loop wrap, and the regenerated gate inventory). It works in the shared tree, so look at `git status` before staging. It was told to report to
`s31-coordinator-2`: send it your address. If it leaves a native change it will be on a local branch for you to land. The inventory decides whether the browser ladder goes on.

## Tools

- `S/coord-scripts/`: `runrow.sh suite/test` and `watch_all.sh <run ids>` need `export SP=<your scratchpad>` (with `$SP/t/`, `$SP/slugs`, `$SP/delivered`; put the four slugs in `slugs`, start with an empty `delivered`). `cmp.py old.json new.json` diffs
  by name; make the JSON files with `python3 tools/coord/allrows.py <results commit> results_graphics|results`. `three.py` compares ours, golden and Flash (read it for the paths it expects).
- `watch_all.sh` was fixed today: the old version skipped any report whose first three lines contained the word "interim", so two finished reports sat unseen for an hour. If a branch goes quiet, look at it directly.
- `tools/coord/land_branch.sh` covers only `SWFModernRuntime/ SWFRecomp/ ruffle-tests/`. It silently skips changes under `scripts/` and elsewhere (it did for `gen_avm1_native_table.py`). After each landing, compare the branch's full file list
  with what you committed. Widening its path list is a small fix worth making.
- Landing: `land_branch.sh` -> check `conflicts` -> copy the `m.*` files -> stage the listed files -> rebuild the recompiler if `SWFRecomp/src` changed -> headline rows -> `check_personal_info.sh` -> commit, push -> `archive_branch.sh` -> ledger.
- "bad tree object" from git's auto-gc is harmless here (the clone lacks some trees on purpose). Leave it.
- Oracle: Windows Flash strictly one capture at a time. `.as` probes build with the `mxmlc` line in `S/w1-avm2-transform-oracle/build_swf.sh`.

## Local oracle requests still open (low priority)

- `w2-version-gating-land` 1 to 3 (text field and button accessors below SWF 8; inherited writes to Stage; `"" + obj` at SWF 7 and 8). `w2-avm2-display` 3 needs real mouse clicks: not possible here.
- `w2-avm1-rows` (level swapDepths onto a level, loadBitmap lossless transparent, AVM2 draw masked, stroke hitTest at scale 2); `w2-avm2-core` 1 to 4; exec-order's two small variants; lifecycle 1, 3, 5, 7.
- Whatever the wave-3 reports ask for. Answers go in `S/w2-local-oracles/VERDICTS.md` or `S/w3-local-oracles/`.

## Pages deploy

Owed once at the end of the session, for real (a green `dry_run` deploys nothing; confirm the Deploy step ran). Browser smokes passed on `878a06fc1`: Doodle Jump, N 984/984, the four init-action tests, HIGH shapes.
The browser session reports no smoke regression with `f4720425d` either. Wave 3 changes rendering, so repeat the shape smoke after it lands.

## Leads not funded

Secondary `_global` stubs (about 330 members, medium to large, real identity risk: `w2-version-gating-land-report.md` section 7); functions as `__proto__` in the prototype walk (same report, section 8);
`simplebutton_childevents_script_order` (NO-GO until FP32 traces of several buttons exist). The trace axis has little left: many of the 84 + 152 rows are recordings of older players or ruled out. Check `NO_GO_REGISTER.md` before funding any.

## Doc updates owed at closeout, on top of the first brief's list

- `PROJECT_STATE.md` (incl. the sandbox_type_remote line), README figures (`SWFRecompDocs/scripts/check_readme_figures.py`), flash_fixes count = 101 (90 tests).
- `NO_GO_REGISTER.md`: matrix_accuracy_test1; FileReference download and postData; swz and `loader_applicationDomain`; sandbox_type_remote; acid-textfield trace; typed-null and primitive_bound prices; LOW curves at 10 twips; the HIGH coverage and `acid-scale` entries;
  `simplebutton_childevents_script_order`.
- `polish-sweep-arc.md` section 32, `graphics-fanout-playbook.md` section 30, `variant-grading.md`, `GNASH_ACCEPTED_DIFFS.md` Inheritance 1b, `2026-11-hittest-shapeflag.md` section 8.
- Memory `next-session-dual-axis-fanout` and the model memories; prune `fanout/*` only after `archive_branch.sh` prints 0 NEW / 0 CHANGED for each; a session 32 line.

## Peers

- REPORT BACK for the whole session goes to `repo-cleanup-discussion-2` (deltas only, format in the first brief).
- Archipelago liaison: `user-decisions-liaison-23`; it is told your name at the handoff.
- Peer messages are information, not the maintainer's approval.

**First act:** when the handshake from `s31-coordinator-2` arrives, reply that you have read this file and the first brief. It then ends its own session.
