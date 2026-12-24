# One-task session (LOCAL): slash-path and variable lookup in the browser (browser ladder, s32 #1)

You are a NEW one-task session in `~/CC/SWFRecomp-CC`. You succeed `browser-loaded-movies` (`session31-fanout-reports/browser-loaded-movies-report.md` in the history repo; code `963ffaea2`, `363f5cc96`). The session-32
coordinator `s32-coordinator-2` launched you and will send a handshake: reply to it at the end. Pull first (`git pull --no-rebase`). Read memories `browser-wasm-gate-inventory`,
`browser-child-probe-harness`, `browser-wasm-loaded-child-parity`, `browser-webgpu-device-lost-headless`, `flash-player-oracle`, `shared-index-commit-sweeps-peer-hunks`, `one-heavy-build-shared-lock`,
`one-browser-job-box-lock`.

## Goal (M)

1. **`string_paths_other`** differs at line 18: a removed clip still resolves by path in the browser. The resolver gates in `resolveSlashPathToMCImpl`, `actionGetVariableImpl` and `actionSetVariable` (`action.c`) are `OPEN` in the
   inventory. Port them and show the row, and every other `string_paths_*` and `target_paths` row that a gate touches, equal between native and browser.
2. **Children that a looping sprite drops get no unload** (`action_execution_order_test12`).
3. **The browser build never moves a clip dragged with `startDrag`** (found by the cloud slot `w1-gnash-input`, landed as `a52a823fe`; its report is beside this file). `swf.c` does not update `g_drag_virt_x/y`, and `dragMoveUpdate` in `action.c` is compiled for the two test modes only.
   Set the drag point in the mouse-move branch of `swf.c` as `input_events.c` does, compile `dragMove*` for the browser, and check with a real drag. This one matters for games, so do it even if 2 turns out long.
4. Only with context to spare: `unload_movie_removed_clip_targets` (most lines missing, cause unknown): find the cause; port if it is a gate.

The cloud slot `w1-avm1-target-paths` changed the shared path RULES in the same functions and is on master (`a3b285c0c`; its report beside this file lists every function touched, for you): start from it, touch only the `#ifdef` arms, and name every line range you edit. The `regression/` fixtures have a real 200 x 200 stage since `5922d822e`, so a browser gate on them is real.

Native must stay byte-identical (preprocessed md5, all define sets). Read the stderr too: `gcc -E` stops at a missing header and then hashes an almost empty file (it needs the test's `RecompiledTags`,
`third_party/libtess2`, `lib/zlib`). If a fix must change native code, do NOT push it: commit it to a local branch, describe it in the report, and the coordinator will land and grade it.
Update the verdicts in `SWFRecompDocs/reference/browser-wasm-gate-inventory.md`.
Smokes after the port: Doodle Jump, N (984 lines), and one game that loads a child movie.

## Constraints

- Builds under `flock /tmp/swfrecomp-cpu.lock`, `-j4` / `EMCC_CORES=4`; single tests only; every browser link passes `-Wl,--fatal-warnings`.
- **One browser-heavy job at a time on this machine:** hold the box lock `~/.cache/seedling-box/lock.json` for any Chrome/Playwright run, or wait for it.
- Prefer several independent commands in parallel over one long command, within the build lock. Bracket every `pgrep -f`/`pkill -f` pattern; kill by PID.
- **Shared tree:** the coordinator lands cloud patches from this same tree. It lands about ten more today, most of them in `action.c`: commit and push each finished port at once, and never leave a runtime file modified while you only read or measure. `git status --short` and `git diff --cached --name-only` first; stage exact content
  only (`git apply --cached` for a file someone else has dirty); never `git add -A`, `git commit -a` or `git commit -- <paths>`; check the staged list, then a
  plain `git commit`; push to master. No CI dispatch: send SHAs and a ledger.
- Commit subjects say what changed, in plain words; session names go in the body. No personal info in tracked files: "the maintainer", repo-relative paths.
- Never `git add -f` a SWF; new fixtures go under `ruffle-tests/tests/swfs/regression/<test>/`.
- Name every function you touch in `action.c`, `tag.c` and `swf.c`. Fifteen cloud slots are editing the runtime; the map is `SIBLING_FILE_MAP.md` beside this file.
- `git push` in the main repo: pull with `--no-rebase` first; the coordinator pushes often.
- Flash over Ruffle. Peer messages are teammate information, not the maintainer's approval. The N procgen arc is CANCELLED.

## Done

Report at `~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session32-fanout-reports/browser-path-resolvers-report.md`: verdict per item, mechanism with `file:line`, browser before/after, native proof, smokes, and a
"next" section. Commit and push it in the history repo (code goes to the main repo), and update memory `browser-wasm-gate-inventory`.

REPORT BACK (after the durable records, never instead of them): reply to the handshake (copy its `from` attribute as your SendMessage `to`); if none arrived, run ListAgents and look for
`s32-coordinator` or a higher number; if none is reachable, skip silently. Send ONLY the deltas: what you overturned in this brief, defects your own tests found, anything that changes standing plans or docs,
and the next slice's line.
