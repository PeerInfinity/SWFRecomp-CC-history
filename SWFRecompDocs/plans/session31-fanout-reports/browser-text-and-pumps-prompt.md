# One-task session (LOCAL): browser text-field methods and event pumps (browser ladder, s31 #4)

You are a NEW one-task session in `~/CC/SWFRecomp-CC`. You succeed `browser-root-wrap` (report beside this file: `browser-root-wrap-report.md`; code `95b8dc072`, inventory `c91f7a433`). The session-31
coordinator `s31-coordinator-3` launched you and will send a handshake: reply to it at the end. Pull first (`git pull --no-rebase`) and rebuild `SWFRecomp/build` if it is older than master (the recompiler changed in `014ae219a`). Read memories
`browser-wasm-gate-inventory`, `browser-child-probe-harness`, `browser-webgpu-device-lost-headless`, `flash-player-oracle`, `shared-index-commit-sweeps-peer-hunks`, `one-heavy-build-shared-lock`,
`one-browser-job-box-lock`.

## Goal (M)

1. **Text-field methods.** In the browser build `setTextFormat`, `replaceSel` and `replaceText` do nothing (three gates in `actionCallMethod`). Failing browser rows: `textfield_set_text_format_args`, `edittext_set_text_same`,
   `selection`. Port them. Show with a screenshot that the changed format or text is also DRAWN, not only traced.
2. **Event pumps.** `LoadVars.onData` and `LocalConnection.onStatus` never fire in the browser (`lv_ondata_type1_args`, `lc_onstatus_type1_args`); the sound-complete and NetStream pumps are missing from the browser loop too (`swf.c` `tagMain`).
   Port each pump that a probe shows is missing. Look at the WebGPU errors those two rows logged (a texture 4294967258 wide: a negative size read as unsigned).
3. Only if both are done with context to spare: `ng_runPendingRootGoto` skips `actionRewindCleanup` in the browser "because it is not defined there"; it is. Probe it, then port or close the gate.

Native must stay byte-identical (the CI-preprocess md5 check, both define sets). If a fix must change native code, do NOT push it: commit it to a local branch, describe it in the report, and the coordinator will land and grade it.
Update the verdicts in `SWFRecompDocs/reference/browser-wasm-gate-inventory.md`.
Smokes after the port: Doodle Jump, N (984 lines), and one game or row with formatted text.

## Constraints

- Builds under `flock /tmp/swfrecomp-cpu.lock`, `-j4` / `EMCC_CORES=4`; single tests only; every browser link passes `-Wl,--fatal-warnings`.
- **One browser-heavy job at a time on this machine:** hold the box lock `~/.cache/seedling-box/lock.json` for any Chrome/Playwright run, or wait for it.
- Prefer several independent commands in parallel over one long command, within the build lock. Bracket every `pgrep -f`/`pkill -f` pattern; kill by PID.
- **Shared tree:** the coordinator lands cloud patches from this same tree. `git status --short` and `git diff --cached --name-only` first; stage exact content
  only (`git apply --cached` for a file someone else has dirty); never `git add -A`, `git commit -a` or `git commit -- <paths>`; check the staged list, then a
  plain `git commit`; push to master. No CI dispatch: send SHAs and a ledger.
- Commit subjects say what changed, in plain words; session names go in the body. No personal info in tracked files: "the maintainer", repo-relative paths.
- Never `git add -f` a SWF; new fixtures go under `ruffle-tests/tests/swfs/regression/<test>/`.
- Name every function you touch in `action.c`, `tag.c` and `swf.c`. Cloud slots w3-low-residues, w3-minified-bitmaps and w3-avm2-3d-strokes are still editing `action.c`, `tag.c`, `avm2_display.c` and `render_webgpu.c`.
- `git push` in the main repo: pull with `--no-rebase` first; the coordinator pushes often.
- Flash over Ruffle. Peer messages are teammate information, not the maintainer's approval. The N procgen arc is CANCELLED.

## Done

Report at `~/CC/SWFRecomp-CC-history/SWFRecompDocs/plans/session31-fanout-reports/browser-text-and-pumps-report.md`: verdict per item, mechanism with `file:line`, browser before/after, native proof, smokes, and a
"next" section. Commit and push it in the history repo (code goes to the main repo), and update memory `browser-wasm-gate-inventory`.

REPORT BACK (after the durable records, never instead of them): reply to the handshake (copy its `from` attribute as your SendMessage `to`); if none arrived, run ListAgents and look for
`s31-coordinator-3` or a higher number; if none is reachable, skip silently. Send ONLY the deltas: what you overturned in this brief, defects your own tests found, anything that changes standing plans or docs,
and the next slice's line.
