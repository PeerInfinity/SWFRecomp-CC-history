# One-task session (LOCAL): loaded movies in the browser (browser ladder, s31 #5)

You are a NEW one-task session in `~/CC/SWFRecomp-CC`. You succeed `browser-text-and-pumps` (report beside this file: `browser-text-and-pumps-report.md`; code `c837f7c86`, `6f5746cb6`). The session-31
coordinator `s31-coordinator-3` launched you and will send a handshake: reply to it at the end. Pull first (`git pull --no-rebase`). Read memories `browser-wasm-gate-inventory`,
`browser-child-probe-harness`, `browser-wasm-loaded-child-parity`, `browser-webgpu-device-lost-headless`, `flash-player-oracle`, `shared-index-commit-sweeps-peer-hunks`, `one-heavy-build-shared-lock`,
`one-browser-job-box-lock`.

## Goal (M)

1. **Loaded-movie group.** Browser rows that differ from their goldens: `avm1_loaded_shell_consumers_seq`, `avm1_loaded_shell_root_lookup`, `avm1_mcl_load_tick` (shell `enterFrame`, `_root` lookup, MovieClipLoader event ticks).
   Find the gates, port them, and show each row equal to its golden.
2. **`call("/mc:frame")` runs in the root** (`actionCall`, two gates, row `call`).
3. Only with context to spare: `string_paths_variable_scopes` (an attached clip's `onEnterFrame` prints nothing in the browser). Find the cause; port if it is a gate.

Native must stay byte-identical (preprocessed md5, all define sets). Read the stderr too: `gcc -E` stops at a missing header and then hashes an almost empty file (it needs the test's `RecompiledTags`,
`third_party/libtess2`, `lib/zlib`). If a fix must change native code, do NOT push it: commit it to a local branch, describe it in the report, and the coordinator will land and grade it.
Update the verdicts in `SWFRecompDocs/reference/browser-wasm-gate-inventory.md`.
Smokes after the port: Doodle Jump, N (984 lines), and one game that loads a child movie.

## Constraints

- Builds under `flock /tmp/swfrecomp-cpu.lock`, `-j4` / `EMCC_CORES=4`; single tests only; every browser link passes `-Wl,--fatal-warnings`.
- **One browser-heavy job at a time on this machine:** hold the box lock `~/.cache/seedling-box/lock.json` for any Chrome/Playwright run, or wait for it.
- Prefer several independent commands in parallel over one long command, within the build lock. Bracket every `pgrep -f`/`pkill -f` pattern; kill by PID.
- **Shared tree:** the coordinator lands cloud patches from this same tree. `git status --short` and `git diff --cached --name-only` first; stage exact content
  only (`git apply --cached` for a file someone else has dirty); never `git add -A`, `git commit -a` or `git commit -- <paths>`; check the staged list, then a
  plain `git commit`; push to master. No CI dispatch: send SHAs and a ledger.
- Commit subjects say what changed, in plain words; session names go in the body. No personal info in tracked files: "the maintainer", repo-relative paths.
- Never `git add -f` a SWF; new fixtures go under `ruffle-tests/tests/swfs/regression/<test>/`.
- Name every function you touch in `action.c`, `tag.c` and `swf.c`. Cloud slots w3-low-residues and w3-bitmap-objects are still editing `tag.c` and `render_webgpu.c`.
- `git push` in the main repo: pull with `--no-rebase` first; the coordinator pushes often.
- Flash over Ruffle. Peer messages are teammate information, not the maintainer's approval. The N procgen arc is CANCELLED.

## Done

Report at `~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session31-fanout-reports/browser-loaded-movies-report.md`: verdict per item, mechanism with `file:line`, browser before/after, native proof, smokes, and a
"next" section. Commit and push it in the history repo (code goes to the main repo), and update memory `browser-wasm-gate-inventory`.

REPORT BACK (after the durable records, never instead of them): reply to the handshake (copy its `from` attribute as your SendMessage `to`); if none arrived, run ListAgents and look for
`s31-coordinator-3` or a higher number; if none is reachable, skip silently. Send ONLY the deltas: what you overturned in this brief, defects your own tests found, anything that changes standing plans or docs,
and the next slice's line.
