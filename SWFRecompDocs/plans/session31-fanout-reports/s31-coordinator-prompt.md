# Session 31 coordinator: corpus fan-out (dual-axis #23), cloud-first, Flash over Ruffle

You are a NEW session: the **coordinator** of fan-out session 31 in `~/CC/SWFRecomp-CC`. You own s31 end to
end: wave 1 → wave 2 → grading → closeout. Nobody else coordinates it. The SWFRecomp-CC coordinator session `repo-cleanup-discussion-2` wrote this brief on 2026-12-23, at the maintainer's request ("I want a full size session"). The maintainer approved the plan: refresh the Ruffle downloads, use the §31.4 board plus the new upstream drift, and start with a fresh baseline run.

**Project state first:** read `SWFRecompDocs/plans/PROJECT_STATE.md` (where the project stands, the ranked "Worth
doing" list in §2, every non-corpus track) and `SWFRecompDocs/plans/NO_GO_REGISTER.md` (every standing NO-GO with its
reopen criterion). Update both at your closeout.

## Where everything lives (decision D3; `SWFRecompDocs/plans/repo-cleanup-plan.md`)

- **Main repo** `~/CC/SWFRecomp-CC` (`PeerInfinity/SWFRecomp-CC`): code, fixtures, CI, and the durable state docs
  only (`PROJECT_STATE.md`, `NO_GO_REGISTER.md`, `polish-sweep-arc.md`, `graphics-fanout-playbook.md`, the other
  plans and arcs). **No report, brief, prompt, patch archive, oracle capture or log is committed here.**
- **History repo** `~/CC/SWFRecomp-CC-history` (`PeerInfinity/SWFRecomp-CC-history`, public): your session dir
  `SWFRecompDocs/plans/session31-fanout-reports/` and every earlier one, at the same relative paths the main repo used.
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
  On that scratch branch it writes `SWFRecompDocs/plans/session31-fanout-reports/<slug>-report.md` (+ `<slug>.patch`
  for wave 2): the history-repo path, so archiving is a 1:1 copy. The branch is never merged.
  - Watch: `SP=<scratch> REPORT_DIR=SWFRecompDocs/plans/session31-fanout-reports tools/coord/watch_reports.sh`
    (run_in_background).
  - Land code: `tools/coord/land_branch.sh origin/fanout/<slug> <scratch>` (lands only `SWFModernRuntime/`,
    `SWFRecomp/`, `ruffle-tests/`).
  - Archive the report: `tools/coord/archive_branch.sh origin/fanout/<slug> SWFRecompDocs/plans/session31-fanout-reports`,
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
`session31-fanout-reports/**/*.swf` is covered. If `git add` says a SWF path is ignored, it is somewhere no rule
allows: move it under `regression/`, or add a `!path` rule in the same commit and name it in the closeout. Check
`git ls-files -ci --exclude-standard -- '*.swf'` is empty in both repos before you push.

## The Flash oracle (memory `flash-player-oracle`)

`tools/flash-oracle/` (`run_trace.py`, `run_image.py`) drives Flash Player 32, locally only. Copy the oracle-traps
section of the previous session's `BRIEFS_COMMON.md` (history repo) into yours, and the current Flash models from
`graphics-fanout-playbook.md` §29.

## Read first

1. `SWFRecompDocs/plans/PROJECT_STATE.md` and `NO_GO_REGISTER.md` (main repo).
2. Memories: `next-session-dual-axis-fanout`, `shared-index-commit-sweeps-peer-hunks`, `flash-over-ruffle-ruling`,
   `flash-player-oracle`, `parallel-fanout-wave-pattern`, `graphics-fanout-playbook`, `ci-baseline-must-be-read-fresh`,
   `corpus-status-diff-tool`, `lowq-sample-point-model-status`, `stroke-snap-low-audit`, `ruffle-matched-is-not-flash-pass`, `ruffle-test-download-sync`, `one-browser-job-box-lock`, `cloud-brief-no-add-repo`, `variant-grading`.
3. `SWFRecompDocs/plans/polish-sweep-arc.md` **§31** (method notes, trace board; §31.4 is your board) and
   `graphics-fanout-playbook.md` **§29** (models, flash_fixes table, pixel board).
4. The previous run of record as your TEMPLATE: `SWFRecomp-CC-history:SWFRecompDocs/plans/session30-fanout-reports/`.
   Copy the shape of `BRIEFS_COMMON.md`, `briefs/` (start the headers from `tools/coord/templates/`), `prompts/`,
   `AGENT_LAUNCH_ORDER.md` and `SIBLING_FILE_MAP.md` into your session dir **in the history repo**.
   s30's `BRIEFS_COMMON.md` predates D3: in your copy, change every "read X in this repo / on origin/master" for a
   session-dir file to the worker's history clone (`/root/history/<path>`), and keep its Delivery rule (commit only
   files under the session dir on `fanout/<slug>`).
5. Tools: `tools/coord/` (above), `scripts/image_status_diff.py --band-floor 0 --max-list 300`, and
   `python3 ruffle-tests/apply_flash_fixes.py --check` (run it in the MAIN tree).

## Baseline (verify before quoting; a NEW baseline run comes first)

The last full graphics run is three weeks old and upstream Ruffle has moved a long way since, so **your first CI
action is a fresh full baseline**: `mode=graphics`, `categories=full`, at master HEAD, before any worker patch lands.
Grade every later interim against that run, never against the older ones.
- **Last full graphics run:** `46943013109` at `627aab5ce` (2026-12-02, the in-browser recompiler accessor fix). Its
  only pass→fail moves were two upstream-drift rows: `avm1/global_proto_decls` (Ruffle `cf438d3c7`) and
  `avm2/allow_networking__none` (Ruffle `04e69d266`). Both are on your board below.
- **Latest no-graphics:** the weekly canary `50600014282` at `48f6ca597` (2026-12-20, scheduled), results `5886f19c6`
  on `origin/ruffle-test-results`. It already downloaded most of the new upstream tests, so it is the closest
  no-graphics reference. Read it fresh (memory `ci-baseline-must-be-read-fresh`).
- **README figures** (checked 2026-12-02): 4,734 upstream rows + 349 `regression` rows = 5,083; the regression suite
  passes 348 of 349. `SWFRecompDocs/scripts/check_readme_figures.py` must pass once your closeout updates them.
- Everything committed after `627aab5ce` up to this brief is docs, CI results or the CLAUDE.md maintainer rule.
- **Known flake:** `from_shumway/as3-loader/bug1157243/empty` (graphics, ±1 load intermittent).

### Upstream drift measured at launch (2026-12-23)

`~/CC/ruffle` was fast-forwarded `0ddd12b6a` → `3e5914c74` (446 commits), and `ruffle-tests/download_tests.sh` was
run locally over every category (no `--clean`; 4701 test dirs installed). Between those two Ruffle commits:
- **155 new test dirs** (88 avm1, 51 avm2, 7 visual, 4 timeline, 2 fonts, 2 swf, 1 stage3d), listed in your session
  dir as `s31-upstream-new-tests.txt`. They appear as new rows in the baseline run: grade them by name, and treat each
  failing one as a board candidate (check golden provenance before funding).
- **35 test dirs whose files changed** (goldens, toml or SWF), including `avm1/globals_swf5/6/7`,
  `avm1/as1_constructor_v6/v7`, `avm1/root_onload`, `avm1/loadmovie_replace_root`, `avm1/timer_run_actions`, gnash
  `TextFormat-v5/v6`, `action_execution_order_test4`, `matrix_test`, `matrix_accuracy_test1`, and acid
  `bitmap-fill-2`, `child`, `clip-3`, `gc`, `image`, `scale`. A pass→fail on one of these is drift until shown
  otherwise (memory `ruffle-test-download-sync`). List them with
  `git -C ~/CC/ruffle diff --name-status 0ddd12b6a 3e5914c74 -- tests/tests/swfs`.
- **3 STALE flash_fixes** (the download's `flash-fix` lines: APPLIED 95, STALE 3):
  `visual/cache_as_bitmap/drawing_api`, `from_shumway/acid/acid-gc`, `from_shumway/acid/acid-scale`. Upstream changed
  these goldens: re-capture each with FP32, then update or retire the entry, and re-run
  `scripts/generate_upstream_reports.py` (CLAUDE.md). CI's download log shows the same check.
- **`~/CC/ruffle` local edits:** the maintainer's oracle edits (exporter automation and trace log, the wgpu draw
  counter) were re-applied on top of the new HEAD. Three `Cargo.toml` conflicts were pure upstream reordering and were
  resolved by hand; `cargo metadata` parses. The pre-update copy is kept as the `git stash` entry "oracle patches
  @0ddd12b6a (pre-update 2026-12-23)": do not drop it. **The exporter binary in `target/release` was NOT rebuilt**, and
  nobody has checked that the edits compile on the new HEAD. If you need the exporter oracle, rebuild it under the CPU
  lock first; if it fails to compile, report that rather than reworking the maintainer's edits.

## Board (ranked; sizes are estimates; detail in arc §31.4, playbook §29, PROJECT_STATE §2)

Size: **full** (the maintainer, 2026-12-23: "I want a full size session"). Fund wave 1 from this board plus what the
baseline run's new and drifted rows add, and re-rank once the baseline is graded.

**Upstream drift (new this session)**
1. The baseline run's **new failing rows** among the 155 new tests, bucketed by owner (memory
   `triage-bucket-by-vm-not-symptom`).
2. **Drifted goldens** among the 35 changed dirs that now fail, plus the two December rows `avm1/global_proto_decls`
   and `avm2/allow_networking__none`. Check Flash provenance first: a golden that FP32 disagrees with becomes a
   flash_fixes entry, not a chase.
3. **The 3 STALE flash_fixes** (FP32 re-captures: local oracle work for you between waves).

**Trace** (arc §31.4)
4. The ~131 rm rows (priced buckets, register §1a). Cheapest named: `Function-v5` (SWF5 `new` sets no
   `__constructor__`, S, + B6 visibility, M); array-v5..v8 B20a (M); Inheritance B17 (M–L); displaylist_depths ranges
   (M); button duplication (M); the ASnative id table beyond 900/901 (generator from gnash `getNative`, L).
5. `for (k in Object)` lists `__proto__,constructor` (FP32: nothing; DONT_ENUM on `_global.Object`'s own slots, S);
   Error.prototype own slots (S).
6. FP32 version value-gating of native members (present but `undefined` below their SWF version, M–L).
7. Exec order residue: `ActionOrderTest3/4/5`, `PlaceAndRemove`, `extend_test` (re-measure each against its FP32
   golden first).
8. L1′ AVM2 loader timing: HELD until a gradeable FP32 capture exists.

**Pixels** (playbook §29)
9. LOW: `style_changes_in_html` field-5 world-y (+904 vs FP32; the switch is not font kind, HTML or zones); the LOW
   glyph chord rule (recompiler, M); the morph_test1 xtrace glyph residue after the 3rd glyph; `acid-scale` tie cost
   (+160; its golden is now STALE, so re-capture first); `scroll_rect_scaled`, `acid-small`; filters LOW (grade vs
   LNX FP32 only).
10. Small leads: `movieclip_hittest_shapeflag` (4 ACCEPTED device-font lines only), the AVM2 twin of the timeline
   font flatten (measured: 2 tiny moves, not landed).

**Not on the board:** Flash-exact HIGH AA and convex stroke excess (NO-GO, register §1b); the runtime player-version
knob (variant-grading step 2, DEFERRED by the maintainer); taking CI results off master (SHELVED by the maintainer,
`SWFRecompDocs/plans/results-off-master-design.md`); anything N.

## Local ladders (one task per session)

- **Browser ladder** (between sessions; next step from arc §31.4): the browser PlaceObject2/Ratio REPLACE-preservation
  and SetInstanceName name-change ports, fixture first. Run it alongside the waves if you want it, one session at a
  time.
- **Optional hitTest slices** (memory `upstream-comparison-doc-directory`): the Drawing-API strokes probe and the
  static DefineShape snap. Fund them only if they rank against the board.
- **N ladder PARKED; N procgen CANCELLED.** Launch neither.
- **One browser-heavy job at a time on this machine** (the maintainer, 2026-12-04; memory `one-browser-job-box-lock`):
  any slice or oracle run that drives Chrome/Playwright (child_probe, `live_recompiler_run.py`, wasm probes) holds the
  box lock `~/.cache/seedling-box/lock.json` or waits for it. Prefer CI for browser gates. Say so in every ladder
  brief.
- Launch with
  `PATH="$PATH:/mnt/c/Windows/System32:/mnt/c/Windows" ~/bin/wsl-launch-claude.sh -m opus -C ~/CC/SWFRecomp-CC -d : -t <slug> -f <brief>`,
  then verify `/proc/<pid>/cwd` and send a handshake. Ladder briefs live in the history repo. Verify each REPORT BACK
  on disk before launching the successor.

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
1. Write a successor brief (`s31-coordinator-2`, then `-3`, …) with the standing constraints, the open items, the peer session addresses
   and pointers into memory.
2. Launch it, send it the handshake, and tell the Archipelago-CC liaison its address.
3. Once the successor confirms it has read the handoff, end the old session by literal PID, after confirming its
   `--name`.

The Archipelago-CC liaison's daily check covers these coordinators.

## Done (closeout checklist)

- **Final grading** in both modes, ledger-exact by name, with 0 regressions or each one explained AGAINST FP32.
- **State docs (main repo):** `PROJECT_STATE.md`, `NO_GO_REGISTER.md`, `polish-sweep-arc.md` **§32**,
  `graphics-fanout-playbook.md` **§30**.
- **History repo:** the session dir complete (every report, patch, ledger, oracle capture), committed and pushed.
- **Memory:** update `next-session-dual-axis-fanout` and any model memory you moved.
- **Branches:** `fanout/*` pruned after `archive_branch.sh` prints 0 NEW / 0 CHANGED for each.
- **Pages:** a REAL deploy (Deploy step ran) if the wasm/runtime/recompiler changed.

REPORT BACK (after the durable records — never instead of them): once the closeout docs are written, memory updated,
and the commits pushed, reply to the handshake message from the session that launched you (copy its `from` attribute as
your SendMessage `to`). If no handshake arrived, run ListAgents and look for the launching session; if it is not
reachable, skip silently: the closeout docs are the record and need no reader. Send ONLY the deltas: what s31 overturned
in this brief (by §), defects your own tests found, anything that changes standing plans or docs, and the s32 line.
