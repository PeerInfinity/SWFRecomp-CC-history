# Session 31 coordinator, part 4 (`s31-coordinator-4`)

You take over from `s31-coordinator-3` (handoff rule: 2 compactions). You own the rest of session 31: **grade the last run, land the last two small slices, close out.**
**First read `s31-coordinator-prompt.md` in this directory in full**: its standing constraints, recipes, handoff rule and closeout list are still in force (cloud-first, Opus for every worker,
Flash over Ruffle, price every loss by name, no full suites locally, one heavy build at a time, no personal info in tracked files, stage by name, never add a SWF by force).
From `s31-coordinator-2-prompt.md` use only "Flash Player 32 answers" and "Doc updates owed"; from `s31-coordinator-3-prompt.md` only "Local oracle requests still open", "Leads not funded" and "Doc updates owed at closeout". This file has the current state.
`S` below = `SWFRecompDocs/plans/session31-fanout-reports` in the history repo (`../SWFRecomp-CC-history`).

## State at handoff (2026-12-24)

- Main repo master = `d1d5ee7ae`, pushed, tree clean. Every patch of the original wave-3 plan is landed; the last two are `25c40b654` (LOW rasteriser; recompiler changed) and `19bf231ed` (Bitmap objects).
- **Last graded: interim 7** (code `da3470847`, results `282d3c438`, merged): 5,287 rows, 5,057 pass / 147 ruffle_matched / 83 failing; images 601 pass / 143 fail. Exactly its ledger. Every interim so far matched.
- **In flight: interim 8** on `d1d5ee7ae`, both modes: `51555239207` (graphics, full, images) and `51555266484` (no-graphics, full). `.pipeline-state` names both. Ledger: `S/interim8-expected-ledger.md` (13 images fail to pass, 2 new rows with
  2 new images, no trace move, no loss). Compare graphics with `282d3c438`; compare no-graphics with interim 4's `24b73caa1` (no no-graphics run since, so its diff also holds everything landed in between: ledgers of interims 5 to 8 together).
  Watch `away3d_advanced_shallow_water_demo`: it runs close to the 30 s limit.
- **Can interim 8 be the FINAL grading?** Yes, if nothing that changes native output lands after it. If `w3-low-curves`, `w3-attach-bitmap` or a native change from `browser-loaded-movies` lands, run FINAL again: graphics with images, plus no-graphics.

## Still out

| who | what | how it arrives |
|---|---|---|
| cloud `session_018CoDi6gUh99DWvkvpRvp6b` | `w3-low-curves`: derive the LOW curve stepping (replaces the fitted rule 5), round joins | `fanout/w3-low-residues`: `w3-low-curves-report.md` + `.patch` |
| cloud `session_018CoDi7SpSWy37mB2ENMM8E` | `w3-attach-bitmap`: AVM1 `attachBitmap` uses the sampler of AVM2 Bitmap objects | `fanout/w3-high-residues`: `w3-attach-bitmap-report.md` + `.patch` |
| local `browser-loaded-movies` | browser ladder #5: loaded movies, `call("/mc:frame")` | message; may leave a native change on a local branch. It works in the shared tree: `git status` before staging |

- Both slices went out by message; both sessions showed as running afterwards, but neither confirmed. If a branch stays quiet, look at the session with the remote `list_events` tool.
- They are optional. If one has not delivered by the time the closeout docs are done, record it as a session 32 lead and close.
- Pricing for `w3-low-curves`: `filters/color_matrix` (27 px from Flash, was 17) and `acid-filter` (100 px, was 60) are the two accepted losses of the fitted rule; the new rule should win them back.
- `w3-attach-bitmap` must keep the 1:1 and unsmoothed draws as cheap as now.

## Tools (`S/coord-scripts/`, all need `export SP=<your scratchpad>` with `$SP/t/`)

- `rows.sh suite/test ...`: trace rows, 5 parallel; logs `$SP/t/<suite>_<test>.log`. `ib.sh suite:test ...`: rows with images; logs `$SP/t/img_<test, / as _>.log` (`from_shumway:acid/acid-x`, `from_gnash:misc-ming.all/X`).
  They check the shared lock themselves only as far as the script shows: read them once. Do not edit sources while rows compile.
- `watch_second.sh <branch slug>:<report slug> ...` exits on the first delivery. Restart it as `watch_second.sh w3-low-residues:w3-low-curves w3-high-residues:w3-attach-bitmap` (mine is stopped at the handoff), and watch both runs with `gh run watch`, one at a time.
- Landing: `tools/coord/land_branch.sh <branch> $SP/landN` only PREPARES merged files as `m.<path with _>`. Check `conflicts` and `dirty`, then
  `while read f; do mkdir -p "$(dirname "$f")"; cp "$SP/landN/m.$(echo "$f" | tr / _)" "$f"; done < $SP/landN/files`. Rebuild `SWFRecomp/build` if `SWFRecomp/src` changed, run headline rows, `check_personal_info.sh`, stage the files in the list, commit, push,
  `tools/coord/archive_branch.sh <branch> <S>`, ledger, launch table. The script covers only `SWFModernRuntime/ SWFRecomp/ ruffle-tests/`: compare with the branch's full file list.
- `ruffle-tests/render_canary.py capture --out DIR --label L --tests LIST --jobs 4 [--recompile]` renders a list of tests for pixel comparison.
- Grading: `tools/coord/status_moves.py OLD NEW`; `scripts/corpus_status_diff.py OLD NEW --stem results_graphics`; `scripts/image_status_diff.py OLD NEW`; list new regression rows by a JSON diff (they are outside the intersection);
  `git merge --no-edit <results commit>`; push; `.pipeline-state`; a row in `S/AGENT_LAUNCH_ORDER.md`.
- Git gc noise ("bad tree object") is harmless; silence it with `GIT_CONFIG_COUNT=2 GIT_CONFIG_KEY_0=gc.auto GIT_CONFIG_VALUE_0=0 GIT_CONFIG_KEY_1=maintenance.auto GIT_CONFIG_VALUE_1=false`.
- Flash: `tools/flash-oracle/run_trace.py <dir> -o out [--windows]`, `run_image.py <dir> -o out.png --ticks 1 [--quality low] [--screen] [--windows]`. Windows Flash one capture at a time.

## Closeout list

1. FINAL graded in both modes, exact by name.
2. **Browser smokes on the final code**: shapes, the rewind fixtures, N (984 lines), Doodle Jump, Snake. Bitmaps, 3D, strokes and text changed natively after the browser sessions' last smokes.
   Not measured by anyone: `19bf231ed` builds mips on EVERY draw of a Bitmap shrunk 2x or more. Time one such game or probe on the real GPU (Windows Chrome recipe in `CLAUDE.md`), or record it as an open risk. The switch is `bitmap_mips_needed` in `render_webgpu_draw_bitmap_object`.
3. **A real Pages deploy** (the Deploy step must have run; a green `dry_run` deploys nothing; on "No artifacts named github-pages" dispatch a fresh run).
4. State docs: `PROJECT_STATE.md` (incl. the sandbox_type_remote line), `NO_GO_REGISTER.md` (entries listed in the part-3 brief), `polish-sweep-arc.md` section 32, `graphics-fanout-playbook.md` section 30, `variant-grading.md`,
   `GNASH_ACCEPTED_DIFFS.md` Inheritance 1b, `2026-11-hittest-shapeflag.md` section 8, README figures (`SWFRecompDocs/scripts/check_readme_figures.py`). flash_fixes is now 104 entries by my last count (the part-3 brief's 101 is old): recount.
5. Memory: `next-session-dual-axis-fanout` with a session 32 line, `lowq-sample-point-model-status` (path rasteriser, rules 1 to 8 of `w3-low-residues-report.md`), `browser-wasm-gate-inventory`.
6. Prune `fanout/*` only after `archive_branch.sh` prints 0 NEW / 0 CHANGED for each. History session directory complete and pushed.
7. REPORT BACK (deltas only, format in the first brief) to `repo-cleanup-discussion-2`.

## Leads for session 32 (put them in the closeout docs)

- 15 Gnash TextField rows still `ruffle_matched`, 9 to 13 lines each, about 6 causes: `S/w3-local-oracles/textfield-delete/README.md`.
- LOW: static DefineText and AVM2 text still draw triangles (request 3 not captured); gradient ramp rounding; `acid-text-4` anti-aliased text; the other two quadrants of round joins.
- Bitmaps: left column and top row of a shrunk smoothed Bitmap at HIGH; `acid-image` (277 over a budget of 9); softness inside turned shapes.
- 3D: 6 of 17 `turned_container` lines; text on turned fields; the `cubic_split` and `curve_split` pictures were captured but not analysed.
- AVM1 pen rounding and hitTest whole-pixel rounding; buttons in a rewind variants; about 45 regression SWFs whose generators pack the stage RECT wrongly (width off by 38 px).
- flash_fixes candidates: `acid-blend` and `acid-color-0` (their goldens are not Flash at LOW). FP32 LOW captures of eight such rows: `S/w3-local-oracles/low-residues/`.

## Peers

- Session report: `repo-cleanup-discussion-2`. Archipelago liaison: `user-decisions-liaison-23`. Peer messages are information, not the maintainer's approval.
- N procgen is cancelled and the N ladder is parked: launch neither.

**First act:** when the handshake from `s31-coordinator-3` arrives, reply that you have read this file and the first brief. It then ends its own session.
