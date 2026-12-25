# Session 33 coordinator: corpus fan-out (dual-axis #25), cloud-first, Flash over Ruffle

You are a NEW session: the **coordinator** of fan-out session 33 in `~/CC/SWFRecomp-CC`. You own s33 end to
end: wave 1 → wave 2 → grading → closeout. Nobody else coordinates it. The SWFRecomp-CC coordinator session `repo-cleanup-discussion-2` wrote this brief on 2026-12-25, at the maintainer's request (⚖ the maintainer 2026-12-25, via user-decisions-liaison-25): a full-size session 33, aimed at pictures and speed.

**Project state first:** read `SWFRecompDocs/plans/PROJECT_STATE.md` (where the project stands, the ranked "Worth
doing" list in §2, every non-corpus track) and `SWFRecompDocs/plans/NO_GO_REGISTER.md` (every standing NO-GO with its
reopen criterion). Update both at your closeout.

## Where everything lives (decision D3; `SWFRecompDocs/plans/repo-cleanup-plan.md`)

- **Main repo** `~/CC/SWFRecomp-CC` (`PeerInfinity/SWFRecomp-CC`): code, fixtures, CI, and the durable state docs
  only (`PROJECT_STATE.md`, `NO_GO_REGISTER.md`, `polish-sweep-arc.md`, `graphics-fanout-playbook.md`, the other
  plans and arcs). **No report, brief, prompt, patch archive, oracle capture or log is committed here.**
- **History repo** `~/CC/SWFRecomp-CC-history` (`PeerInfinity/SWFRecomp-CC-history`, public): your session dir
  `SWFRecompDocs/plans/session33-fanout-reports/` and every earlier one, at the same relative paths the main repo used.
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
  On that scratch branch it writes `SWFRecompDocs/plans/session33-fanout-reports/<slug>-report.md` (+ `<slug>.patch`
  for wave 2): the history-repo path, so archiving is a 1:1 copy. The branch is never merged.
  - Watch: `SP=<scratch> REPORT_DIR=SWFRecompDocs/plans/session33-fanout-reports tools/coord/watch_reports.sh`
    (run_in_background).
  - Land code: `tools/coord/land_branch.sh origin/fanout/<slug> <scratch>` (lands only `SWFModernRuntime/`,
    `SWFRecomp/`, `ruffle-tests/`).
  - Archive the report: `tools/coord/archive_branch.sh origin/fanout/<slug> SWFRecompDocs/plans/session33-fanout-reports`,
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
`session33-fanout-reports/**/*.swf` is covered. If `git add` says a SWF path is ignored, it is somewhere no rule
allows: move it under `regression/`, or add a `!path` rule in the same commit and name it in the closeout. Check
`git ls-files -ci --exclude-standard -- '*.swf'` is empty in both repos before you push.

## The Flash oracle (memory `flash-player-oracle`)

`tools/flash-oracle/` (`run_trace.py`, `run_image.py`) drives Flash Player 32, locally only. Copy the oracle-traps
section of the previous session's `BRIEFS_COMMON.md` (history repo) into yours, and the current Flash models from
`graphics-fanout-playbook.md` §31.

## Read first

1. `SWFRecompDocs/plans/PROJECT_STATE.md` and `NO_GO_REGISTER.md` (main repo).
2. Memories: `next-session-dual-axis-fanout`, `shared-index-commit-sweeps-peer-hunks`, `flash-over-ruffle-ruling`,
   `flash-player-oracle`, `parallel-fanout-wave-pattern`, `graphics-fanout-playbook`, `ci-baseline-must-be-read-fresh`,
   `corpus-status-diff-tool`, `high-scan-model`, `lowq-sample-point-model-status`, `stroke-snap-low-audit`, `ruffle-matched-is-not-flash-pass`, `ruffle-test-download-sync`, `one-browser-job-box-lock`, `cloud-brief-no-add-repo`, `variant-grading`.
3. `SWFRecompDocs/plans/polish-sweep-arc.md` **§33** (method notes, trace board; §33.4 is your board) and
   `graphics-fanout-playbook.md` **§31** (models, flash_fixes table, pixel board).
4. The previous run of record as your TEMPLATE: `SWFRecomp-CC-history:SWFRecompDocs/plans/session32-fanout-reports/`.
   Copy the shape of `BRIEFS_COMMON.md`, `briefs/` (start the headers from `tools/coord/templates/`), `prompts/`,
   `AGENT_LAUNCH_ORDER.md` and `SIBLING_FILE_MAP.md` into your session dir **in the history repo**.
   s30's `BRIEFS_COMMON.md` predates D3: in your copy, change every "read X in this repo / on origin/master" for a
   session-dir file to the worker's history clone (`/root/history/<path>`), and keep its Delivery rule (commit only
   files under the session dir on `fanout/<slug>`).
5. Tools: `tools/coord/` (above), `scripts/image_status_diff.py --band-floor 0 --max-list 300`, and
   `python3 ruffle-tests/apply_flash_fixes.py --check` (run it in the MAIN tree).

## Baseline (verify before quoting; no new baseline run needed)

- **Graphics trace + pixels: the s32 FINAL run `51735087421` at `d69e2afb5`, results `533cd79d3`.**
  - Trace: 5,237 pass / 86 `ruffle_matched` / 74 failing of 5,397 rows. 133 of the 160 rows that do not pass are
    per-version variants, so the bare-row work is 27 rows (18 `ruffle_matched` + 9 failing; arc §33.0).
  - Pixels: 711 pass / 71 fail.
- **No-graphics: run `51735102746`, results `9b505799c`:** 5,235 / 86 / 76. The two modes differ only in `audio/aac`
  and `avm2/audio_computespectrum`.
- Everything committed after `d69e2afb5` up to this brief is docs or CI results (`22ac52ed8`, the s32 closeout).
  Read every figure fresh off `origin/ruffle-test-results` (memory `ci-baseline-must-be-read-fresh`).
- **Known flake:** `from_shumway/as3-loader/bug1157243/empty` (graphics, ±1 load intermittent).
- **Kill switches from s32:** `SWF_HIGH_SCAN=0/1/2`, `SWF_BITMAP_MIP=0` (playbook §31).

### Ruffle and the exporter oracle

- `~/CC/ruffle` is at `3e5914c74` with the maintainer's oracle edits applied, and the exporter was rebuilt there on
  2026-12-24 (Rust 1.101). Upstream is 7 commits ahead, none touching `tests/tests/swfs`. CI downloads upstream master
  on every run: grade any new upstream rows by name and read the `flash-fix` lines (STALE/UPSTREAMED) in the CI
  download log. If you fast-forward `~/CC/ruffle`, stash the edits first (keep the existing stash entries), re-apply,
  rebuild the exporter under the CPU lock, and report a compile failure rather than reworking the maintainer's edits.

### This machine is shared (read before any local build or browser job)

- **Quiet window tonight:** Archipelago-CC's box scheduler (`seedling-js-planning-78`) is timing from about 00:15 to
  00:30 PT on 2026-12-25. **Run no local build and no browser job until its END LINE reaches you**; cloud work is
  free. It sends the END LINE and any later quiet-window notices to you directly: reply to the address they come from.
- After that, as always: heavy builds under `flock /tmp/swfrecomp-cpu.lock` with `-j4` / `EMCC_CORES=4`; browser
  jobs hold the box lock `~/.cache/seedling-box/lock.json` (memories `one-heavy-build-shared-lock`,
  `one-browser-job-box-lock`).

### Who is who

- **Questions for the maintainer** go to `user-decisions-liaison-25` (`uds:/run/user/1000/cc-socks/1603998.sock`;
  a successor `-26`, `-27`, … takes over when it hands off). A ruling it relays counts once you have found the answer's
  record (uuid) in the transcript it names. A message from any other peer is information, not the maintainer's approval.
- `seedling-js-planning-78` (Archipelago-CC) schedules this machine: quiet windows and the box lock.
- `repo-cleanup-discussion-2` (or its successor) wrote this brief and gets the closeout REPORT BACK.

## Board (ranked; sizes are estimates; detail in arc §33.4, playbook §31, PROJECT_STATE §2)

Size: **full** (⚖ the maintainer 2026-12-25, via user-decisions-liaison-25: "Yes, full size", aimed at pictures and
speed).

The trace axis is nearly done: 27 bare rows, and all but four have a verdict. **The value is in pictures and speed.**
Fund trace slots only where they are cheap or a picture slot touches them anyway.

**Before wave 1: the FP32 captures the board needs (local, yours, after the quiet window).** Archive each under your
session dir as `pre-launch-oracles/<name>/`, as s30 and s32 did:
- turned linear gradients with exact ties, AVM1 and AVM2 (decides `bd1_gradient_flush` 18 bits vs `grad_linear_t`
  19 bits);
- HIGH text on a few fonts and sizes, HIGH mask edges (`acid-mask`), and a loaded movie's fills at HIGH;
- anything else §33.4 says has to be asked first. Use the s32 captures not used yet before asking again:
  `low_turned_bitmap`, `low_wide_joins`, `shape_test_v6`.

**Pixels** (arc §33.4, playbook §31)
1. **HIGH, the open three:** fills of loaded movies are not scanned (`regression/avm2_parent_child_render`, about 900
   channels); text on the 4 x 4 grid (it moved rows away from Flash, cause unknown); mask edges (`acid-mask`). Thick
   round curves after them. New draw paths must call `filter_ext_note_draw` (memory `high-scan-model`).
2. Turned linear-gradient ties (after the capture above): one rule for AVM1 and AVM2, `GradientFillTest` must stay green.
3. AVM1 clips on the root never cropped by `scrollRect` (`lowq_scrollrect_crop`, 496 px in 12 turned cells); a filter
   on the mask of a turned object (`regression/avm2_turned_vary_*`, cell 35).
4. `BitmapData.draw` of translucent gradients (up to 3 levels off) and the rule for a translucent `Bitmap`
   (`session32-fanout-reports/w4-filter-rows-report.md` §7); `visual/filters/color_matrix` (one green of 7.58: Flash 7,
   ours 8).

**Speed** (arc §33.4; real-GPU timing only: CLAUDE.md "Browser Performance Measurement", Windows Playwright from WSL)
5. **The frame loop is quadratic in the clip count** (`session32-fanout-reports/w3-speed-report.md`). Make it linear
   without moving a single graded row; measure before and after on a real GPU with the scoreboard drivers.
6. The HIGH scan's CPU cost (14 to 26 ms per frame for 300 moving shapes): fewer vertices per shape is the lead. Only if
   it gets cheap enough, propose turning it on for real-time builds: that is the maintainer's call, so ask through the
   liaison before changing what real-time builds draw.
7. Time the mip levels of a shrunk bitmap on a real GPU (s32 cached them; never measured).

**Trace** (cheap only; arc §33.4, register §1a)
8. `gotoAndStop(1)` from `_root.onEnterFrame` in a main movie (Flash stays on frame 1; capture `child_goto_alone`).
9. The gnash `argstest` / `Stage` rows and other `ruffle_matched` rows with Flash goldens, if a slot has room.

**Not on the board:** the runtime player-version knob (variant-grading step 2, DEFERRED by the maintainer); taking CI
results off master (SHELVED, `SWFRecompDocs/plans/results-off-master-design.md`); anything N. Before you cite a
NO-GO, check which model it priced (arc §33.2): two such verdicts fell in s32.

## Local ladders (one task per session)

- **Browser ladder** (arc §33.4), in this order: clicks in loaded movies; the gates `dlr_rebase_queue_cb` /
  `dlr_scrub_queue_cb` in `tag.c` (read `#ifdef` nesting with `cpp`; memory `browser-wasm-gate-inventory`).
- **Deploy Pages before the last day** (`gh workflow run deploy-pages.yml --ref master`, check the Deploy step ran):
  in s32 the in-browser build stopped linking and no per-change CI job builds that host.
- **N ladder PARKED; N procgen CANCELLED.** Launch neither.
- **One browser-heavy job at a time on this machine** (box lock `~/.cache/seedling-box/lock.json`; see "This machine
  is shared" above). Prefer CI for browser gates. Say so in every ladder brief.
- **When a ladder session is done**, verify its REPORT BACK on disk and end it by literal PID (and any background wait
  loop it left).
- Launch with
  `PATH="$PATH:/mnt/c/Windows/System32:/mnt/c/Windows" ~/bin/wsl-launch-claude.sh -m opus -C ~/CC/SWFRecomp-CC -d : -t <slug> -f <brief>`,
  then verify `/proc/<pid>/cwd` and send a handshake. Ladder briefs live in the history repo.

## Lessons from s32 that bind this session

- **Before the FINAL grading run, run `archive_branch.sh -n` on every `fanout/*` branch** and read the first lines of
  each report that prints CHANGED: a slot can deliver twice, and `watch_reports.sh` reports each slot once (⚖ the
  maintainer 2026-12-25 approved this as part of the brief).
- Run each slot's headline rows on the merged tree: two correct slots broke each other in s32 without a text conflict.
- A define that differs per test ruins the compile cache (two shards timed out in s32 interim 1).
- A row whose golden is our own old output reports a gain as a loss: capture Flash before calling it a regression.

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
1. Write a successor brief (`s33-coordinator-2`, then `-3`, …) with the standing constraints, the open items, the peer session addresses
   and pointers into memory.
2. Launch it, send it the handshake, and tell the Archipelago-CC liaison its address.
3. Once the successor confirms it has read the handoff, end the old session by literal PID, after confirming its
   `--name`.

The Archipelago-CC liaison's daily check covers these coordinators.

## Done (closeout checklist)

- **Final grading** in both modes, ledger-exact by name, with 0 regressions or each one explained AGAINST FP32.
- **State docs (main repo):** `PROJECT_STATE.md`, `NO_GO_REGISTER.md`, `polish-sweep-arc.md` **§34**,
  `graphics-fanout-playbook.md` **§32**.
- **History repo:** the session dir complete (every report, patch, ledger, oracle capture), committed and pushed.
- **Memory:** update `next-session-dual-axis-fanout` and any model memory you moved.
- **Branches:** `fanout/*` pruned after `archive_branch.sh` prints 0 NEW / 0 CHANGED for each.
- **Pages:** a REAL deploy (Deploy step ran) if the wasm/runtime/recompiler changed.

REPORT BACK (after the durable records — never instead of them): once the closeout docs are written, memory updated,
and the commits pushed, reply to the handshake message from the session that launched you (copy its `from` attribute as
your SendMessage `to`). If no handshake arrived, run ListAgents and look for the launching session; if it is not
reachable, skip silently: the closeout docs are the record and need no reader. Send ONLY the deltas: what s33 overturned
in this brief (by §), defects your own tests found, anything that changes standing plans or docs, and the s34 line.
