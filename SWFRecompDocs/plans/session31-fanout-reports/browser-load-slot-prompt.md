# One-task session (LOCAL): browser onLoad slot and goto load slot, and the smokes owed (browser ladder, s31 #2)

You are a NEW one-task session in `~/CC/SWFRecomp-CC`. You succeed `browser-replace-setname` (report beside this file: `browser-replace-setname-report.md`; its branch landed on master as
`878a06fc1`). The session-31 coordinator `s31-coordinator-2` launched you and will send a handshake: reply to it at the end. Pull first (`git pull --no-rebase`) and rebuild
`SWFRecomp/build`: the recompiler changed several times on 2026-12-23. Read memories `browser-wasm-gate-inventory`, `browser-attached-timeline-shared-pump`, `browser-child-probe-harness`,
`browser-webgpu-device-lost-headless`, `flash-player-oracle`, `shared-index-commit-sweeps-peer-hunks`, `one-heavy-build-shared-lock`, `one-browser-job-box-lock`.

## Goal (S/M), in this order

1. **Smokes owed before the next Pages deploy. Do these first and report the result to the coordinator as soon as you have it.**
   - Doodle Jump on current master: its generated C changed with `878a06fc1` and that build was never run. Same method and count as your predecessor's report (their occasional miss, root frame 0 to 2, is
     old). A new kind of miss is a regression: say so before you do anything else.
   - One AVM1 movie with `Object.registerClass` classes set up in DoInitAction, in a real browser build. `d9e2d5856` runs init actions from the queue, before the browser's early class-constructor pass, and
     was only syntax-checked for the browser. Compare its trace with native and with the Flash golden (gnash `registerclass_test3`, `InitActionTest` and `action_execution_order_test10` are candidates).
   - N: 984/984. One quick look at a HIGH-quality shape test in the browser: `662097b28` changed the vertex shader and was never run there.
2. **Browser `loop_test10` (line 6) and `RegisterClassTest4` (line 3)** differ from FP32. Start at the CI-only gates in `queue_placed_mc_onload` and `load_deferred` (`99162544a`). `d9e2d5856` then added the
   rewind's shadow slot and instance numbers inside the "survives the rewind" blocks of `tagPlaceObject2` / `tagPlaceObject2Ratio`, also CI-only: `loop_test10` needs those blocks in the browser.
   Port the CI behaviour; native must stay byte-identical (the CI-preprocess md5 check, both define sets).
3. **Delete the unreachable folding code** in `SWFRecomp/src/swf.cpp` (`buffered_removes`, `depth_clip_actions`, the `tagReplaceObject2RatioWithClipActions` emission) if you can show the generated C is
   byte-identical over the local corpus. Put it on a local branch, not on master: the coordinator lands it. Drop this item if it is not clean.

If a fix must change native code, do NOT push it: commit it to a local branch, describe it in the report, and the coordinator will land and grade it.

## Constraints

- Builds under `flock /tmp/swfrecomp-cpu.lock`, `-j4` / `EMCC_CORES=4`; single tests only; every browser link passes `-Wl,--fatal-warnings`.
- **One browser-heavy job at a time on this machine:** hold the box lock `~/.cache/seedling-box/lock.json` for any Chrome/Playwright run, or wait for it.
- Prefer several independent commands in parallel over one long command, within the build lock. Bracket every `pgrep -f`/`pkill -f` pattern; kill by PID.
- **Shared tree:** the coordinator lands cloud patches from this same tree. `git status --short` and `git diff --cached --name-only` first; stage exact content
  only (`git apply --cached` for a file someone else has dirty); never `git add -A`, `git commit -a` or `git commit -- <paths>`; check the staged list, then a
  plain `git commit`; push to master. No CI dispatch: send SHAs and a ledger.
- Commit subjects say what changed, in plain words; session names go in the body. No personal info in tracked files: "the maintainer", repo-relative paths.
- Never `git add -f` a SWF; new fixtures go under `ruffle-tests/tests/swfs/regression/<test>/`.
- Name every function you touch in `tag.c` / `tag_stubs.c`: cloud slots w2-avm2-display, w2-version-gating-land and w3-oracle-followups are still editing `tag.c`, `avm2_display.c` and `action.c`.
- Flash over Ruffle. Peer messages are teammate information, not the maintainer's approval. The N procgen arc is CANCELLED.

## Done

Report at `~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session31-fanout-reports/browser-load-slot-report.md`: verdict per item, mechanism with `file:line`, browser before/after, native proof, smokes, and a
"next" section. Commit and push it in the history repo (code goes to the main repo), and update memory `browser-wasm-gate-inventory`.

REPORT BACK (after the durable records, never instead of them): reply to the handshake (copy its `from` attribute as your SendMessage `to`); if none arrived, run ListAgents and look for
`s31-coordinator-2` or a higher number; if none is reachable, skip silently. Send ONLY the deltas: what you overturned in this brief, defects your own tests found, anything that changes standing plans or docs,
and the next slice's line.
