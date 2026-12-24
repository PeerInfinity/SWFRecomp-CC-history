# One-task session (LOCAL): browser root loop wrap (browser ladder, s31 #3)

You are a NEW one-task session in `~/CC/SWFRecomp-CC`. You succeed `browser-load-slot` (report beside this file: `browser-load-slot-report.md`; code `f4720425d`, plus the dead-code removal `c98bbca66`). The session-31
coordinator `s31-coordinator-2` launched you and will send a handshake: reply to it at the end. Pull first (`git pull --no-rebase`) and rebuild `SWFRecomp/build` if it is older than master. Read memories
`browser-wasm-gate-inventory`, `browser-child-probe-harness`, `browser-webgpu-device-lost-headless`, `flash-player-oracle`, `shared-index-commit-sweeps-peer-hunks`, `one-heavy-build-shared-lock`,
`one-browser-job-box-lock`.

## Goal (S/M)

1. **Root loop wrap.** `g_pending_natural_wrap_promote` (`SWFModernRuntime/src/libswf/swf.c`, about line 1475) is offscreen-only, "pending probe coverage". It is the likely, untested reason for three failures in browser gnash
   `place_and_remove_object_insane_test`. Prove or refute that first. If it holds, port it; probe the Snake restart flow, N (984/984) and Doodle Jump (judge by the per-tick root-frame log, not by polling) before and after.
   Native must stay byte-identical (the CI-preprocess md5 check, both define sets).
2. **Regenerate `SWFRecompDocs/reference/browser-wasm-gate-inventory.md`**: three browser sessions this month moved its gates. List what is still CI-only, with one line each on whether a browser probe shows a difference.
   That list decides whether the ladder goes on, so mark the gates that have no observable effect as closed.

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
- Name every function you touch in `tag.c` / `tag_stubs.c`: cloud slots w2-avm2-display, w2-version-gating-land, w3-oracle-followups, w3-low-residues and w3-high-residues are still editing `tag.c`, `avm2_display.c` and `action.c`.
- Flash over Ruffle. Peer messages are teammate information, not the maintainer's approval. The N procgen arc is CANCELLED.

## Done

Report at `~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session31-fanout-reports/browser-root-wrap-report.md`: verdict per item, mechanism with `file:line`, browser before/after, native proof, smokes, and a
"next" section. Commit and push it in the history repo (code goes to the main repo), and update memory `browser-wasm-gate-inventory`.

REPORT BACK (after the durable records, never instead of them): reply to the handshake (copy its `from` attribute as your SendMessage `to`); if none arrived, run ListAgents and look for
`s31-coordinator-2` or a higher number; if none is reachable, skip silently. Send ONLY the deltas: what you overturned in this brief, defects your own tests found, anything that changes standing plans or docs,
and the next slice's line.
