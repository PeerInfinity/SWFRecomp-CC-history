# Session 34 coordinator: corpus fan-out (dual-axis #26), cloud-first, Flash over Ruffle

You are a NEW session: the **coordinator** of fan-out session 34 in `~/CC/SWFRecomp-CC`. You own s34 end to
end: wave 1 → wave 2 → grading → closeout. Nobody else coordinates it. The SWFRecomp-CC coordinator session `repo-cleanup-discussion-2` wrote this brief on 2026-12-26, at the maintainer's request (⚖ the maintainer 2026-12-26, via user-decisions-liaison-25): a smaller session 34, on the short board s33 left.

**Project state first:** read `SWFRecompDocs/plans/PROJECT_STATE.md` (where the project stands, the ranked "Worth
doing" list in §2, every non-corpus track) and `SWFRecompDocs/plans/NO_GO_REGISTER.md` (every standing NO-GO with its
reopen criterion). Update both at your closeout.

## Where everything lives (decision D3; `SWFRecompDocs/plans/repo-cleanup-plan.md`)

- **Main repo** `~/CC/SWFRecomp-CC` (`PeerInfinity/SWFRecomp-CC`): code, fixtures, CI, and the durable state docs
  only (`PROJECT_STATE.md`, `NO_GO_REGISTER.md`, `polish-sweep-arc.md`, `graphics-fanout-playbook.md`, the other
  plans and arcs). **No report, brief, prompt, patch archive, oracle capture or log is committed here.**
- **History repo** `~/CC/SWFRecomp-CC-history` (`PeerInfinity/SWFRecomp-CC-history`, public): your session dir
  `SWFRecompDocs/plans/session34-fanout-reports/` and every earlier one, at the same relative paths the main repo used.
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
  On that scratch branch it writes `SWFRecompDocs/plans/session34-fanout-reports/<slug>-report.md` (+ `<slug>.patch`
  for wave 2): the history-repo path, so archiving is a 1:1 copy. The branch is never merged.
  - Watch: `SP=<scratch> REPORT_DIR=SWFRecompDocs/plans/session34-fanout-reports tools/coord/watch_reports.sh`
    (run_in_background).
  - Land code: `tools/coord/land_branch.sh origin/fanout/<slug> <scratch>` (lands only `SWFModernRuntime/`,
    `SWFRecomp/`, `ruffle-tests/`).
  - Archive the report: `tools/coord/archive_branch.sh origin/fanout/<slug> SWFRecompDocs/plans/session34-fanout-reports`,
    then stage by name, commit and push in the history repo.
- **Local ladder sessions** you launch: their briefs go to the history repo too (`SWFRecompDocs/prompts/` or your
  session dir); their durable results go to the main repo's state docs.

## Standing directives (all from the maintainer; memories hold the detail)

- **Cloud-first, Opus for everything** (memory `next-session-dual-axis-fanout`).
  - Every diagnosis and implementation slot is a cloud session in env "SWFRecomp fan-out" (`env_01QSs9FrDsLyis2RzQXg1UrW`).
  - Launch each with `scripts/fanout_cloud_worker.sh <slug> <prompt>`; it delivers ONLY on `fanout/<slug>`.
  - You stay local for merges, CI, results accounting and the oracles.
- **Size:** smaller this time (the maintainer, 2026-12-26): at most 20 cloud slots in at most 3 waves, a limit set by the brief writer (see "Board").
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
`session34-fanout-reports/**/*.swf` is covered. If `git add` says a SWF path is ignored, it is somewhere no rule
allows: move it under `regression/`, or add a `!path` rule in the same commit and name it in the closeout. Check
`git ls-files -ci --exclude-standard -- '*.swf'` is empty in both repos before you push.

## The Flash oracle (memory `flash-player-oracle`)

`tools/flash-oracle/` (`run_trace.py`, `run_image.py`) drives Flash Player 32, locally only. Copy the oracle-traps
section of the previous session's `BRIEFS_COMMON.md` (history repo) into yours, and the current Flash models from
`graphics-fanout-playbook.md` §32.

## Read first

1. `SWFRecompDocs/plans/PROJECT_STATE.md` and `NO_GO_REGISTER.md` (main repo).
2. Memories: `next-session-dual-axis-fanout`, `shared-index-commit-sweeps-peer-hunks`, `flash-over-ruffle-ruling`,
   `flash-player-oracle`, `parallel-fanout-wave-pattern`, `graphics-fanout-playbook`, `ci-baseline-must-be-read-fresh`,
   `corpus-status-diff-tool`, `high-scan-model`, `lowq-sample-point-model-status`, `stroke-snap-low-audit`, `ruffle-matched-is-not-flash-pass`, `ruffle-test-download-sync`, `one-browser-job-box-lock`, `cloud-brief-no-add-repo`, `variant-grading`.
3. `SWFRecompDocs/plans/polish-sweep-arc.md` **§34** (method notes, trace board; §34.4 is your board) and
   `graphics-fanout-playbook.md` **§32** (models, flash_fixes table, pixel board).
4. The previous run of record as your TEMPLATE: `SWFRecomp-CC-history:SWFRecompDocs/plans/session33-fanout-reports/`.
   Copy the shape of `BRIEFS_COMMON.md`, `briefs/` (start the headers from `tools/coord/templates/`), `prompts/`,
   `AGENT_LAUNCH_ORDER.md` and `SIBLING_FILE_MAP.md` into your session dir **in the history repo**.
   s30's `BRIEFS_COMMON.md` predates D3: in your copy, change every "read X in this repo / on origin/master" for a
   session-dir file to the worker's history clone (`/root/history/<path>`), and keep its Delivery rule (commit only
   files under the session dir on `fanout/<slug>`).
5. Tools: `tools/coord/` (above), `scripts/image_status_diff.py --band-floor 0 --max-list 300`, and
   `python3 ruffle-tests/apply_flash_fixes.py --check` (run it in the MAIN tree).

## Baseline (verify before quoting; no new baseline run needed)

- **Graphics trace + pixels: the s33 FINAL run `51879825415` at `ecd4d7731`.**
  - Trace: 5,421 pass / 81 `ruffle_matched` / 75 failing of 5,577 rows. The 23 bare rows that do not pass are in
    register §1a or `ruffle-tests/policy/` (arc §34.0); the rest are per-version variants.
  - Pixels: 870 pass / 41 fail / 9 ignored.
- **No-graphics: run `51879827536`:** 5,419 / 81 / 77 (differs only in `audio/aac` and
  `avm2/audio_computespectrum`).
- After `ecd4d7731`: `00c980ae7` (in-browser recompiler page only, `DYNAMIC_HOST`; no graded build compiles it), then
  docs and CI results up to `daa946bd9`. Read every figure fresh off `origin/ruffle-test-results` (memory
  `ci-baseline-must-be-read-fresh`).
- **Known flake:** `from_shumway/as3-loader/bug1157243/empty` (graphics, ±1 load intermittent).
- **Kill switches:** `SWF_HIGH_SCAN=0`, `SWF_HIGH_SCENE=0`, `SWF_BITMAP_MIP=0` (playbook §32).

### Ruffle and the exporter oracle

- `~/CC/ruffle` is at `3e5914c74` with the maintainer's oracle edits applied; the exporter was built there on
  2026-12-24 (Rust 1.101). CI downloads upstream master on every run: grade any new upstream rows by name and read the
  `flash-fix` lines (STALE/UPSTREAMED) in the CI download log. If you fast-forward `~/CC/ruffle`, stash the edits first
  (keep the existing stash entries), re-apply, rebuild the exporter under the CPU lock, and report a compile failure
  rather than reworking the maintainer's edits.

### This machine is shared

- Heavy builds under `flock /tmp/swfrecomp-cpu.lock` with `-j4` / `EMCC_CORES=4`; browser jobs (child_probe,
  `replay_input.py`, wasm probes) hold the box lock `~/.cache/seedling-box/lock.json` (memories
  `one-heavy-build-shared-lock`, `one-browser-job-box-lock`). Real-GPU timing needs a quiet window agreed with the box
  scheduler: ask, wait for START, send END (arc §34.3).

### Who is who

- **Questions for the maintainer** go to `user-decisions-liaison-25` (`uds:/run/user/1000/cc-socks/1603998.sock`;
  a successor `-26`, … takes over when it hands off). A ruling it relays counts once you have found the answer's record
  (uuid) in the transcript it names. A message from any other peer is information, not the maintainer's approval.
- The box scheduler is Archipelago-CC's `seedling-js-planning-N` (currently `-81`,
  `uds:/run/user/1000/cc-socks/687012.sock`); it announces its successors.
- `repo-cleanup-discussion-2` (or its successor) wrote this brief and gets the closeout REPORT BACK.

## Board (ranked; sizes are estimates; detail in arc §34.4, playbook §32, PROJECT_STATE §2)

Size: **smaller than s33** (⚖ the maintainer 2026-12-26, via user-decisions-liaison-25: "Yes, but smaller"). The size
chosen for it: **at most 20 cloud slots in at most 3 waves** (s33 ran 43 in 7), plus the browser ladder. Stop early
and close out if wave 2 lands little; a short session that closes cleanly is the goal. This overrides the template's
"full size is the standing default".

**Before wave 1 (local, yours): the FP32 captures the board needs.** Archive each as `pre-launch-oracles/<name>/`:
- "advanced" text near ties: one picture per glyph pair at 1/20 px pen steps in a "pixel" field; `duplicate_font`
  with the font renamed;
- the mouse cases not captured yet: two overlapping buttons that both have methods; `enabled = false` on a clip with
  clip events or `trackAsMenu` (the oracle replays the mouse on Linux);
- root pictures for the 11 rows of `wrapper_goldens.txt`.
Ask Flash at every version that matters, not at two (arc §34.3).

**Browser (the biggest gap left)**
1. **`HIGH_SCENE` and `EXACT_BLEND` in browser builds:** 69 of 437 pictures have more pixels off in "accurate" than in
   the graded build. s33 found real-time builds lose no frames with HIGH edges on a real GPU (register §2 "Overturned
   in s33"); measure the same for these two in a quiet window before turning them on.
2. The mouse is off by the canvas border (`compute_canvas_mouse_pos` in `render_webgpu.c`: take off `clientLeft` /
   `clientTop`). Small.
3. **A button's actions run when the frame is drawn, not at the mouse event** (`tagShowFrame`, `swf.c`). The clean fix
   changes when actions run in every game: prototype it, test it with `replay_input.py` and the games (N, Snake, Doodle
   Jump, Seedling), and **ask the maintainer through the liaison before landing it**.

**Pixels**
4. "Advanced" text near ties, after the captures; fonts with the same outlines share zones in Flash.
5. Circle curve steps (`avm1_mask_edges_high`, 20 px per circle one sub-pixel too wide; 768 roundings already tried:
   read that report before funding).
6. Small ones, only if a slot has room: `hqs_cxform_alpha`; a nested clip with a blend mode loses its crop; blur alone;
   an object at x.45 px at LOW (direct capture rounds up, `draw` rounds down).

**Trace** (cheap only)
7. `SetVariable` with `this.v` or `:v` sets nothing in Flash; SWF 6 clips named `number` / `object` hidden by the
   global class (`w7-field-variables-report.md`). The mouse cases above, once captured.

**Not on the board:** fields without "use outlines" when `embedFonts` is false (NO-GO, priced); the runtime
player-version knob (DEFERRED); taking CI results off master (SHELVED); anything N. Before you cite a NO-GO, check
which model it priced (arc §33.2).

## Local ladders (one task per session)

- **Browser ladder:** board items 1 to 3 may run as local slices when they need a real browser or GPU; one at a time
  (box lock). Play the public page like a visitor, with the mouse (`tools/browser-test/child_probe/replay_input.py`),
  before and after any browser landing (arc §34.3).
- **Deploy Pages before the last day** (`gh workflow run deploy-pages.yml --ref master`; check the Deploy step ran).
- **N ladder PARKED; N procgen CANCELLED.** Launch neither.
- **When a ladder session is done**, verify its REPORT BACK on disk and end it by literal PID (and any background wait
  loop it left).
- Launch with
  `PATH="$PATH:/mnt/c/Windows/System32:/mnt/c/Windows" ~/bin/wsl-launch-claude.sh -m opus -C ~/CC/SWFRecomp-CC -d : -t <slug> -f <brief>`,
  then verify `/proc/<pid>/cwd` and send a handshake. Ladder briefs live in the history repo.

## Lessons that bind this session (s32, s33)

- **Before the FINAL grading run, run `archive_branch.sh -n` on every `fanout/*` branch** and read each report that
  prints CHANGED: a slot can deliver twice.
- Launch cloud slots one after another (three at once raced on `git fetch`).
- Run each slot's headline rows on the merged tree; capture a slot's open questions before its landing goes public.
- "Pass" is not "exact": read the pixel count before calling a build exact.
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
1. Write a successor brief (`s34-coordinator-2`, then `-3`, …) with the standing constraints, the open items, the peer session addresses
   and pointers into memory.
2. Launch it, send it the handshake, and tell the Archipelago-CC liaison its address.
3. Once the successor confirms it has read the handoff, end the old session by literal PID, after confirming its
   `--name`.

The Archipelago-CC liaison's daily check covers these coordinators.

## Done (closeout checklist)

- **Final grading** in both modes, ledger-exact by name, with 0 regressions or each one explained AGAINST FP32.
- **State docs (main repo):** `PROJECT_STATE.md`, `NO_GO_REGISTER.md`, `polish-sweep-arc.md` **§35**,
  `graphics-fanout-playbook.md` **§33**.
- **History repo:** the session dir complete (every report, patch, ledger, oracle capture), committed and pushed.
- **Memory:** update `next-session-dual-axis-fanout` and any model memory you moved.
- **Branches:** `fanout/*` pruned after `archive_branch.sh` prints 0 NEW / 0 CHANGED for each.
- **Pages:** a REAL deploy (Deploy step ran) if the wasm/runtime/recompiler changed.

REPORT BACK (after the durable records — never instead of them): once the closeout docs are written, memory updated,
and the commits pushed, reply to the handshake message from the session that launched you (copy its `from` attribute as
your SendMessage `to`). If no handshake arrived, run ListAgents and look for the launching session; if it is not
reachable, skip silently: the closeout docs are the record and need no reader. Send ONLY the deltas: what s34 overturned
in this brief (by §), defects your own tests found, anything that changes standing plans or docs, and the s35 line.
