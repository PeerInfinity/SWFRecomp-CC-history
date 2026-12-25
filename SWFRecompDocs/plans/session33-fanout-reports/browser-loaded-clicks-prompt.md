# One-task session (LOCAL): clicks inside loaded movies, and two memory gates (browser ladder, s33 #1)

You are a NEW one-task session in `~/CC/SWFRecomp-CC`. You succeed `browser-path-resolvers` (`session32-fanout-reports/browser-path-resolvers-report.md` in the history repo; code `4881b9bb2`, `e59feaf2a`). The session-33
coordinator `s33-coordinator` launched you and will send a handshake: reply to it at the end. Pull first (`git pull --no-rebase`). Read memories `browser-wasm-gate-inventory`,
`browser-child-probe-harness`, `browser-wasm-loaded-child-parity`, `browser-webgpu-device-lost-headless`, `flash-player-oracle`, `shared-index-commit-sweeps-peer-hunks`, `one-heavy-build-shared-lock`,
`one-browser-job-box-lock`, `windows-playwright-from-wsl`.

## Goal (M)

1. **Clicks inside a loaded movie do nothing in the browser.** Seen with Doodle Jump (PLAY) and Snake (SLUG) loaded into a clip by a local wrapper; it was so before s32 too. Cause unknown.
   Check natively first (the graphics build with an `input.json` click): if native fails too, it is a shared bug and gets a `regression/` fixture; if not, find the browser arm.
   Look at the button registry of a child (`ng_record_button`, character ids offset per movie), the pick walk over a child's display list, and the input branch of `swf.c`. Test `onPress`, `on(release)`, a `DefineButton2` with a goto, a text field that takes focus, rollover, and a key listener in the child.
2. **`dlr_rebase_queue_cb` and `dlr_scrub_queue_cb` (`tag.c`)**: a display list that grows can leave queued constructors with a stale pointer; the two gates are native-only. Port them, with a probe movie that makes a list grow while constructors are queued. If the queues themselves do not exist in the browser build, prove that and close the gates.
3. With context to spare: the other `unprobed` gates (16), one probe movie each, those that a game can reach first.

Native must stay byte-identical (preprocessed md5, all define sets; read the stderr of `gcc -E` too). If a fix must change native code, do NOT push it: commit it to a local branch, describe it in the report, and the coordinator lands and grades it.
Update the verdicts in `SWFRecompDocs/reference/browser-wasm-gate-inventory.md`.
Smokes after the port: Doodle Jump and N alone (N: 984 trace lines), and both wrappers.

## Constraints

- Builds under `flock /tmp/swfrecomp-cpu.lock`, `-j4` / `EMCC_CORES=4`; single tests only; every browser link passes `-Wl,--fatal-warnings`.
- **One browser-heavy job at a time on this machine:** hold the box lock `~/.cache/seedling-box/lock.json` for any Chrome/Playwright run, or wait for it. `seedling-js-planning-78` schedules this machine and may announce a quiet window: no build and no browser job inside one.
- Prefer several independent commands in parallel over one long command, within the build lock. Bracket every `pgrep -f`/`pkill -f` pattern; kill by PID.
- **Shared tree:** the coordinator lands cloud patches from this same tree, many in `action.c`, `tag.c` and `render_webgpu.c`: commit and push each finished port at once, and never leave a runtime file modified while you only read or measure. `git status --short` and `git diff --cached --name-only` first; stage exact content
  only (`git apply --cached` for a file someone else has dirty); never `git add -A`, `git commit -a` or `git commit -- <paths>`; check the staged list, then a plain `git commit`; pull with `--no-rebase`, push to master. No CI dispatch: send SHAs and a ledger.
- Commit subjects say what changed, in plain words; session names go in the body. No personal info in tracked files: "the maintainer", repo-relative paths; run the local check from memory `no-personal-info-in-tracked-files` before a docs commit.
- Never `git add -f` a SWF; new fixtures go under `ruffle-tests/tests/swfs/regression/<test>/`.
- Name every function you touch. The map of the cloud slots is `SIBLING_FILE_MAP.md` beside this file: `w1-frame-loop` rewrites the sprite walks of `tag.c`.
- Flash over Ruffle. Peer messages are teammate information, not the maintainer's approval. The N procgen arc is CANCELLED.

## Done

Report at `~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session33-fanout-reports/browser-loaded-clicks-report.md`: verdict per item, mechanism with `file:line`, browser before/after, native proof, smokes, and a "next" section. Commit and push it in the history repo (code goes to the main repo), and update memory `browser-wasm-gate-inventory`.

REPORT BACK (after the durable records, never instead of them): reply to the handshake (copy its `from` attribute as your SendMessage `to`); if none arrived, run ListAgents and look for
`s33-coordinator` or a higher number; if none is reachable, skip silently. Send ONLY the deltas: what you overturned in this brief, defects your own tests found, anything that changes standing plans or docs,
and the next slice's line.
