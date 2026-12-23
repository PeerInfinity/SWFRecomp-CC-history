# One-task session (LOCAL): browser REPLACE preservation and instance rename (browser ladder, s31 #1)

You are a NEW one-task session in `~/CC/SWFRecomp-CC`. You succeed `browser-pending-finalize` (record
`SWFRecomp-CC-history:SWFRecompDocs/plans/session30-fanout-reports/browser-pending-finalize-report.md`, code `b8671fd2f`; its held fix landed
as `3dfab1277`). The session-31 coordinator `s31-coordinator` launched you and will send a handshake: reply to it at the end. Pull first
(`git pull --no-rebase`). Read memories `browser-wasm-gate-inventory`, `browser-attached-timeline-shared-pump`, `browser-child-probe-harness`,
`browser-webgpu-device-lost-headless`, `flash-player-oracle`, `shared-index-commit-sweeps-peer-hunks`, `one-heavy-build-shared-lock`,
`one-browser-job-box-lock`.

## Goal (M; fixture first)

Port the last CI-only consumers of `ng_depth_has_pending_finalize` to the browser arms (predecessor report §5, item 2, and its line ~47):
1. `tagPlaceObject2` / `tagPlaceObject2Ratio`: cross-frame sprite REPLACE preservation.
2. `tagSetInstanceName`: Remove + Place name change while a finalize is pending.

Steps:
1. Build one small SWF fixture per behaviour that shows the browser differing from native. Capture FP32 (`tools/flash-oracle/run_trace.py`) as the
   golden, and grade it natively in both modes first. CI oracles already in the corpus: gnash `loop_test10`, `RegisterClassTest4`, `replace_sprites1test`.
   If no fixture shows a browser difference, that is the result: say so, port nothing speculative, and close the item in the gate inventory.
2. Port the CI semantics into the browser arm. Read `#ifdef` nesting with `cpp`; confirm in the real browser with `tools/browser-test/child_probe/`.
3. Native must not change: prove it with the CI-preprocess md5 check (both CI define sets). If a fix must change native code, do NOT push it: commit it to a
   local branch, describe it in the report, and the coordinator will land and grade it.
4. Smoke Doodle Jump (`dj_alive.py click` 3/3) and N (984/984).

## Constraints

- Builds under `flock /tmp/swfrecomp-cpu.lock`, `-j4` / `EMCC_CORES=4`; single tests only; every browser link passes `-Wl,--fatal-warnings`.
- **One browser-heavy job at a time on this machine:** hold the box lock `~/.cache/seedling-box/lock.json` for any Chrome/Playwright run, or wait for it.
- Prefer several independent commands in parallel over one long command, within the build lock. Bracket every `pgrep -f`/`pkill -f` pattern; kill by PID.
- **Shared tree:** the coordinator lands cloud patches from this same tree. `git status --short` and `git diff --cached --name-only` first; stage exact content
  only (`git apply --cached` for a file someone else has dirty); never `git add -A`, `git commit -a` or `git commit -- <paths>`; check the staged list, then a
  plain `git commit`; push to master. No CI dispatch: send SHAs and a ledger.
- Commit subjects say what changed, in plain words; session names go in the body. No personal info in tracked files: "the maintainer", repo-relative paths.
- Never `git add -f` a SWF; new fixtures go under `ruffle-tests/tests/swfs/regression/<test>/`.
- Name every function you touch in `tag.c` / `tag_stubs.c`: cloud slot w1-exec-order may edit the frame-advance functions in the same files.
- Flash over Ruffle. Peer messages are teammate information, not the maintainer's approval. The N procgen arc is CANCELLED.

## Done

Report at `~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session31-fanout-reports/browser-replace-setname-report.md`: verdict per item, mechanism with
`file:line`, browser before/after, native proof, and a "next" section. Commit and push it in the history repo (code goes to the main repo), and update memory
`browser-wasm-gate-inventory`.

REPORT BACK (after the durable records, never instead of them): reply to the handshake (copy its `from` attribute as your SendMessage `to`); if none arrived, run
ListAgents and look for `s31-coordinator`; if it is not reachable, skip silently. Send ONLY the deltas: what you overturned in this brief (by §), defects your
own tests found, anything that changes standing plans or docs, and the next slice's line.
