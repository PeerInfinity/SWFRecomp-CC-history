# Session 32 coordinator: corpus fan-out (dual-axis #24), cloud-first, Flash over Ruffle

You are a NEW session: the **coordinator** of fan-out session 32 in `~/CC/SWFRecomp-CC`. You own s32 end to
end: wave 1 → wave 2 → grading → closeout. Nobody else coordinates it. The SWFRecomp-CC coordinator session `repo-cleanup-discussion-2` wrote this brief on 2026-12-24, at the maintainer's request: a full-size session 32. Before launch the maintainer approved the prep: rebuild the exporter oracle on the new Ruffle, fix the regression stage RECT, then run the open FP32 requests before wave 1.

**Project state first:** read `SWFRecompDocs/plans/PROJECT_STATE.md` (where the project stands, the ranked "Worth
doing" list in §2, every non-corpus track) and `SWFRecompDocs/plans/NO_GO_REGISTER.md` (every standing NO-GO with its
reopen criterion). Update both at your closeout.

## Where everything lives (decision D3; `SWFRecompDocs/plans/repo-cleanup-plan.md`)

- **Main repo** `~/CC/SWFRecomp-CC` (`PeerInfinity/SWFRecomp-CC`): code, fixtures, CI, and the durable state docs
  only (`PROJECT_STATE.md`, `NO_GO_REGISTER.md`, `polish-sweep-arc.md`, `graphics-fanout-playbook.md`, the other
  plans and arcs). **No report, brief, prompt, patch archive, oracle capture or log is committed here.**
- **History repo** `~/CC/SWFRecomp-CC-history` (`PeerInfinity/SWFRecomp-CC-history`, public): your session dir
  `SWFRecompDocs/plans/session32-fanout-reports/` and every earlier one, at the same relative paths the main repo used.
  It holds this brief, `BRIEFS_COMMON.md`, `briefs/`, `prompts/`, `AGENT_LAUNCH_ORDER.md`, `SIBLING_FILE_MAP.md`,
  ledgers, oracle captures, and every worker report and patch. Commit there by name and push it **before** you launch
  any worker that must read it (cloud workers clone GitHub). Cite its files from the main repo as
  `SWFRecomp-CC-history:<path>`.
- **Cloud briefs never attach the history repo** (the maintainer, 2026-12-04): attaching it makes the cloud session
  call `add_repo`, which pops a permission prompt. Every cloud brief that cites history-repo files carries this line:
  "⛔ Do not call add_repo. The history repo is public: read a report with
  `curl -fsSL https://raw.githubusercontent.com/PeerInfinity/SWFRecomp-CC-history/<sha>/<path>`, or
  `git clone --depth 1` it (read-only; never push there)." Where a worker needs only a few facts from an earlier
  report, paste those lines into its brief with the report's sha/path instead. The worker headers in
  `tools/coord/templates/` already carry the line.
- **Coordinator tools** live at `tools/coord/` in the main repo (do NOT copy them into the session dir):
  `land_branch.sh`, `archive_branch.sh`, `watch_reports.sh`, `allrows.py`, `status_moves.py`, `status_moves_ng.py`.
  Each takes `--help` except the three Python ones (see `tools/coord/README.md`).
- **Worker delivery:** a cloud worker pushes `fanout/<slug>` to the MAIN repo (the only repo its session can push).
  On that scratch branch it writes `SWFRecompDocs/plans/session32-fanout-reports/<slug>-report.md` (+ `<slug>.patch`
  for wave 2): the history-repo path, so archiving is a 1:1 copy. The branch is never merged.
  - Watch: `SP=<scratch> REPORT_DIR=SWFRecompDocs/plans/session32-fanout-reports tools/coord/watch_reports.sh`
    (run_in_background).
  - Land code: `tools/coord/land_branch.sh origin/fanout/<slug> <scratch>` (lands only `SWFModernRuntime/`,
    `SWFRecomp/`, `ruffle-tests/`).
  - Archive the report: `tools/coord/archive_branch.sh origin/fanout/<slug> SWFRecompDocs/plans/session32-fanout-reports`,
    then stage by name, commit and push in the history repo.
- **Local ladder sessions** you launch: their briefs go to the history repo too (`SWFRecompDocs/prompts/` or your
  session dir); their durable results go to the main repo's state docs.

## Standing directives (all from the maintainer; memories hold the detail)

- **Cloud-first, Opus for everything** (memory `next-session-dual-axis-fanout`).
  - Every diagnosis and implementation slot is a cloud session in env "SWFRecomp fan-out" (`env_01QSs9FrDsLyis2RzQXg1UrW`).
  - Launch each with `scripts/fanout_cloud_worker.sh <slug> <prompt>`; it delivers ONLY on `fanout/<slug>`.
  - You stay local for merges, CI, results accounting and the oracles.
- **Size:** full size is the standing default (memory `fanout-credits-diminishing-returns-ok`).
- **Interim grading runs are graphics-only; the FINAL run adds the no-graphics leg**, plus any interim that lands
  no-graphics-only code (`swf_core.c`, `tag_stubs.c`, `#ifdef NO_GRAPHICS` arms; CLAUDE.md).
- **One heavy local build at a time** (memory `one-heavy-build-shared-lock`): `flock /tmp/swfrecomp-cpu.lock`, `-j4` /
  `EMCC_CORES=4`. **Never run full suites locally.**
- **Commit subjects say what changed, in plain words**; slice names, plan §numbers, ruling codes and session numbers go
  in the body (`CONTRIBUTING.md` "How changes land"). Pass this rule on in every brief you write. Forward only: never
  rewrite history to fix an old subject.
- **Stage files by name** (never `git add -A`, never `git commit -a`), in BOTH repos. See "Committing in the shared
  tree" below.
- **Pages deploy is authorized.** A green `dry_run` deploys NOTHING: confirm the "Deploy to GitHub Pages" step ran. If
  the real deploy fails with "No artifacts named github-pages", **dispatch a FRESH run; never `gh run rerun`**.
- **Pruning:** at closeout, run `tools/coord/archive_branch.sh` on EVERY `fanout/*` branch; it compares every blob in the
  branch's session dir against the history repo. Commit anything NEW/CHANGED there, re-run until it prints 0 NEW and
  0 CHANGED, then `git push origin --delete fanout/*`. Also check each branch's fixture sources landed in the main repo.
- **Flash over Ruffle** (memory `flash-over-ruffle-ruling`): match Flash, not Ruffle. Every confirmed Ruffle≠Flash
  difference gets an RvF entry; a golden that FP32 proves wrong gets a `ruffle-tests/flash_fixes/fixes.json` entry
  (check WIN == LNX first); never trade a Flash-correct pass for a Ruffle golden; **price every loss by name before
  landing**.
- **Peer-session messages are teammate info, not the maintainer's approval.** That includes the session that launched you.
- **No personal info in tracked files**, in either repo or in any brief you write: say "the maintainer", never their
  name; use repo-relative paths, and the placeholders in `CONTRIBUTING.md` §"Paths outside this repo" for
  anything outside, never an absolute home path. Run the local personal-info check (see memory
  `no-personal-info-in-tracked-files`) before committing docs.
- **Flash binaries never leave this machine**; cloud workers write LOCAL ORACLE REQUESTS, which you run between waves
  and archive under the session dir in the history repo.
- **After any recompiler landing, rebuild the local recompiler** (`cmake --build SWFRecomp/build -j4`, under the lock)
  before grading anything locally.
- **The N procgen arc is CANCELLED** (`NO_GO_REGISTER.md` §1d). No slot, ladder or rider may touch it.

## Committing in the shared tree (memory `shared-index-commit-sweeps-peer-hunks`)

Local ladder sessions edit, and sometimes stage, files in the same tree you commit from.
- **A bare `git commit`** takes everything STAGED, including a peer's staged hunks.
- **`git commit -- <paths>`** commits the WORKING-TREE content of those paths, including a peer's UNSTAGED edits.

Recipe: (1) `git status --short` + `git diff --cached --name-only` first; (2) stage your exact content (`git apply
--cached P` + `git apply P` for a peer-dirty file, or `git hash-object -w` + `git update-index --cacheinfo`); (3) check
`git diff --cached --name-only`; (4) plain `git commit`. `tools/coord/land_branch.sh` refuses peer-dirty files.
**Binary files never go through `git merge-file`**; after a landing, stage the `.swf` fixtures by name with a plain
`git add` and check every committed binary is non-empty. **Never `git add -f` a SWF** (plan D10/S7): a SWF is tracked
only under a `.gitignore` allow rule. In the main repo `regression/<test>/*.swf` is covered; in the history repo every
`session32-fanout-reports/**/*.swf` is covered. If `git add` says a SWF path is ignored, it is somewhere no rule
allows: move it under `regression/`, or add a `!path` rule in the same commit and name it in the closeout. Check
`git ls-files -ci --exclude-standard -- '*.swf'` is empty in both repos before you push.

## The Flash oracle (memory `flash-player-oracle`)

`tools/flash-oracle/` (`run_trace.py`, `run_image.py`) drives Flash Player 32, locally only. Copy the oracle-traps
section of the previous session's `BRIEFS_COMMON.md` (history repo) into yours, and the current Flash models from
`graphics-fanout-playbook.md` §30.

## Read first

1. `SWFRecompDocs/plans/PROJECT_STATE.md` and `NO_GO_REGISTER.md` (main repo).
2. Memories: `next-session-dual-axis-fanout`, `shared-index-commit-sweeps-peer-hunks`, `flash-over-ruffle-ruling`,
   `flash-player-oracle`, `parallel-fanout-wave-pattern`, `graphics-fanout-playbook`, `ci-baseline-must-be-read-fresh`,
   `corpus-status-diff-tool`, `lowq-sample-point-model-status`, `stroke-snap-low-audit`, `ruffle-matched-is-not-flash-pass`, `ruffle-test-download-sync`, `one-browser-job-box-lock`, `cloud-brief-no-add-repo`, `variant-grading`.
3. `SWFRecompDocs/plans/polish-sweep-arc.md` **§32** (method notes, trace board; §32.4 is your board) and
   `graphics-fanout-playbook.md` **§30** (models, flash_fixes table, pixel board).
4. The previous run of record as your TEMPLATE: `SWFRecomp-CC-history:SWFRecompDocs/plans/session31-fanout-reports/`.
   Copy the shape of `BRIEFS_COMMON.md`, `briefs/` (start the headers from `tools/coord/templates/`), `prompts/`,
   `AGENT_LAUNCH_ORDER.md` and `SIBLING_FILE_MAP.md` into your session dir **in the history repo**.
   s30's `BRIEFS_COMMON.md` predates D3: in your copy, change every "read X in this repo / on origin/master" for a
   session-dir file to the worker's history clone (`/root/history/<path>`), and keep its Delivery rule (commit only
   files under the session dir on `fanout/<slug>`).
5. Tools: `tools/coord/` (above), `scripts/image_status_diff.py --band-floor 0 --max-list 300`, and
   `python3 ruffle-tests/apply_flash_fixes.py --check` (run it in the MAIN tree).

## Baseline (verify before quoting; no new baseline run needed)

- **Graphics trace + pixels: the s31 FINAL run `51580925053` at `4ac92a155`, results `a8e8fc22b`.**
  - Trace: 5,064 pass / 147 `ruffle_matched` / 83 failing of 5,294 rows. 136 of the 230 rows that do not pass are
    per-version variants, so the bare-row work is 76 `ruffle_matched` + 18 failing (arc §32).
  - Pixels: 621 pass / 129 fail.
- **No-graphics: run `51580929727`, results `5dbd369de`:** 5,062 / 147 / 85. The two modes differ only in `audio/aac`
  and `avm2/audio_computespectrum`.
- **After s31:** the regression-fixture stage fix `5922d822e` (64 SWFs in 54 `regression/` dirs had a -38.4 x 400
  stage and drew nothing in the browser; now 200 x 200 via `stage_rect()` in `regression/_lib/avm1asm.py`). Its graphics
  run `51635935908` (default categories) moved 0 rows of 5,294; `regression` is 433/433; one golden
  (`avm1_mcl_holder_totalframes`, `bt:34`) is now an FP32 capture. The same bad RECT literal is still in about 130
  generators under `SWFRecomp/tests/` and 6 under `demos/runtime-swf/` (unchecked; fix them only if a slot grades those
  in the browser).
- Everything committed after `111ce55a0` up to this brief is docs or CI results. Read every figure fresh off
  `origin/ruffle-test-results` (memory `ci-baseline-must-be-read-fresh`).
- **Known flake:** `from_shumway/as3-loader/bug1157243/empty` (graphics, ±1 load intermittent).

### Ruffle and the exporter oracle (2026-12-24)

- `~/CC/ruffle` is at `3e5914c74` (s31's download point) with the maintainer's oracle edits re-applied (exporter
  automation and trace log, the wgpu draw counter). Upstream is 7 commits ahead, none touching `tests/tests/swfs`;
  CI downloads upstream master on every run, so any new upstream rows simply appear in your first run: grade them by
  name, and read the `flash-fix` lines in the CI download log (the STALE/UPSTREAMED check of the 104 entries).
- Rust is now 1.101 (the new Ruffle needs ≥ 1.100). **The exporter was rebuilt on 2026-12-24** at `3e5914c74` with
  the edits: it builds clean, and `avm1/array_concat --trace-log` equals its golden. If you fast-forward `~/CC/ruffle`,
  stash the edits first (`git stash push`, keep the existing stash entries), re-apply them, and rebuild the exporter
  under the CPU lock; report a compile failure rather than reworking the maintainer's edits.

## Board (ranked; sizes are estimates; detail in arc §32.4, playbook §30, PROJECT_STATE §2)

Size: **full** (the maintainer's standing default, memory `fanout-credits-diminishing-returns-ok`).

**Before wave 1: the open FP32 oracle requests (local, yours).** As s30 did (`session30-fanout-reports/pre-launch-oracles/`),
run them first so wave-1 briefs cite Flash output instead of guesses. Archive each under your session dir as
`pre-launch-oracles/<name>/`:
- the three in `session31-fanout-reports/w3-low-curves-report.md` §"LOCAL ORACLE REQUESTS" (LOW): curves that turn
  back in y; one round cap per cell every 7.5° (widths 6, 8, 10, 12); flat starts h = 3 to 12;
- the still-open rows of `session31-fanout-reports/w2-local-oracles/VERDICTS.md` that the oracle can run (mouse-driven
  ones cannot run here: leave them documented);
- the captures named as missing in arc §32.4 (a `loadMovie` image at 40 % and 150 %, a 1:1 `attachBitmap` at x.4, a
  turned AVM2 `Bitmap`), and anything §32.4 says "FP32 has to be asked first" (AVM1 pen rounding, whole-pixel `hitTest`
  rounding, buttons in a rewind).

**Trace** (arc §32.4)
1. The 15 gnash `TextField-v6..v8` rows (all `ruffle_matched`, 9 to 13 lines each, about 6 causes; table in
   `session31-fanout-reports/w3-local-oracles/textfield-delete/README.md`). Best value on the axis.
2. Bare `ruffle_matched` rows that have Flash goldens (check provenance first; memory `ruffle-matched-is-not-flash-pass`).
3. 3D containers: six of 17 `turned_container` lines; text on turned fields; analyse the captured `cubic_split` and
   `curve_split` pictures.
4. AVM1 pen rounding, whole-pixel rounding in `hitTest`, buttons in a rewind (after the oracle answers above).
5. Not funded unless they rank: the secondary `_global` stubs, functions as `__proto__`,
   `simplebutton_childevents_script_order` (register §1a).

**Pixels** (arc §32.4, playbook §30)
6. LOW: round caps on off-45° legs, flat curve starts 3 to 8 px high, curves that turn back in y, thin strokes still on
   the old chord counts (all after the pre-launch captures).
7. Bitmaps: the outline of turned `attachBitmap` clips at HIGH; the first column and row of shrunk smoothed bitmaps;
   the black edge pixels Flash paints when an unsmoothed edge falls on a pixel centre.
8. **Perf, small:** a bitmap shrunk 2x or more rebuilds its mips on every draw (about 0.5 ms per 512 x 512 draw on a
   real GPU, playbook §30): cache them until the `BitmapData` changes. Real-GPU timing only (CLAUDE.md, Windows
   Playwright).
9. flash_fixes candidates `acid-blend` and `acid-color-0` (their goldens are not Flash at LOW; FP32 LOW captures of
   eight such rows are in `session31-fanout-reports/w3-local-oracles/low-residues/`). Read
   `w3-local-oracles/pixel-provenance/` before funding any pixel row.

**Not on the board:** Flash-exact HIGH AA and convex stroke excess (NO-GO, register §1b); the runtime player-version
knob (variant-grading step 2, DEFERRED by the maintainer); taking CI results off master (SHELVED by the maintainer,
`SWFRecompDocs/plans/results-off-master-design.md`); anything N.

## Local ladders (one task per session)

- **Browser ladder** (arc §32.4; inventory 371 sites, 20 `OPEN`, 18 unprobed), in this order:
  1. `string_paths_other`: the resolver gates in `resolveSlashPathToMCImpl`, `actionGetVariableImpl`,
     `actionSetVariable`.
  2. Children dropped by a looping sprite get no unload (`action_execution_order_test12`).
  3. `unload_movie_removed_clip_targets` (cause unknown).
  The `regression/` fixtures now draw in the browser (stage fix `5922d822e`), so browser gates on them are real.
- **N ladder PARKED; N procgen CANCELLED.** Launch neither.
- **One browser-heavy job at a time on this machine** (the maintainer, 2026-12-04; memory `one-browser-job-box-lock`):
  any slice or oracle run that drives Chrome/Playwright (child_probe, `live_recompiler_run.py`, wasm probes) holds the
  box lock `~/.cache/seedling-box/lock.json` or waits for it. Prefer CI for browser gates. Say so in every ladder
  brief.
- **When a ladder session is done**, verify its REPORT BACK on disk and end it by literal PID (and any background wait
  loop it left), so finished sessions do not pile up.
- Launch with
  `PATH="$PATH:/mnt/c/Windows/System32:/mnt/c/Windows" ~/bin/wsl-launch-claude.sh -m opus -C ~/CC/SWFRecomp-CC -d : -t <slug> -f <brief>`,
  then verify `/proc/<pid>/cwd` and send a handshake. Ladder briefs live in the history repo.

## Landing and grading recipes

- **Land:** `tools/coord/land_branch.sh`, or `git apply --check`, `git apply`, `git apply --check -R`. Append-only files
  (canary list, regression README, RvF, `fixes.json`) are appended by script. Conflicts: `git merge-file` against the
  merge-base, text only. Commit per "Committing in the shared tree". Then archive the branch's report
  (`tools/coord/archive_branch.sh`) and push the history repo.
- **Grade:** merge `origin/ruffle-test-results` after every run; `tools/coord/allrows.py` and diff by name against the
  previous run; `image_status_diff.py`; check every move against the ledgers.
- **Watching runs:** poll `gh run view --json status` in a background loop; never kill a peer's watcher.
- **Recovery:** a shard that fails in setup publishes partial results (hundreds of `pass → None` rows). Run
  `gh run rerun --failed` and grade only the republished commit.

## Handoff (the maintainer, 2026-12-02)

A long-running coordinator hands off at its next record-and-push point once its transcript shows **2 compactions**:
`grep -a -c '"subtype":"compact_boundary"' <session>.jsonl`. Count only this pattern, because the
`isCompactSummary` pattern double-counts.
- **Context left:** ≤40% counts as 1 compaction, ≤25% as 2.
- **Replan points:** a replan point the maintainer set also triggers a handoff, once there has been ≥1 compaction.

The handoff has standing approval:
1. Write a successor brief (`s32-coordinator-2`, then `-3`, …) with the standing constraints, the open items, the peer session addresses
   and pointers into memory.
2. Launch it, send it the handshake, and tell the Archipelago-CC liaison its address.
3. Once the successor confirms it has read the handoff, end the old session by literal PID, after confirming its
   `--name`.

The Archipelago-CC liaison's daily check covers these coordinators.

## Done (closeout checklist)

- **Final grading** in both modes, ledger-exact by name, with 0 regressions or each one explained AGAINST FP32.
- **State docs (main repo):** `PROJECT_STATE.md`, `NO_GO_REGISTER.md`, `polish-sweep-arc.md` **§33**,
  `graphics-fanout-playbook.md` **§31**.
- **History repo:** the session dir complete (every report, patch, ledger, oracle capture), committed and pushed.
- **Memory:** update `next-session-dual-axis-fanout` and any model memory you moved.
- **Branches:** `fanout/*` pruned after `archive_branch.sh` prints 0 NEW / 0 CHANGED for each.
- **Pages:** a REAL deploy (Deploy step ran) if the wasm/runtime/recompiler changed.

REPORT BACK (after the durable records — never instead of them): once the closeout docs are written, memory updated,
and the commits pushed, reply to the handshake message from the session that launched you (copy its `from` attribute as
your SendMessage `to`). If no handshake arrived, run ListAgents and look for the launching session; if it is not
reachable, skip silently: the closeout docs are the record and need no reader. Send ONLY the deltas: what s32 overturned
in this brief (by §), defects your own tests found, anything that changes standing plans or docs, and the s33 line.
