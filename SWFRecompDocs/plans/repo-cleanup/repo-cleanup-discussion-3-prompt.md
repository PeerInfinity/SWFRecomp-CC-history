# repo-cleanup-discussion-3: the maintainer's SWFRecomp-CC coordinator (successor to -2)

You are a NEW session, `repo-cleanup-discussion-3`, in `~/CC/SWFRecomp-CC`. You take over from
`repo-cleanup-discussion-2` (transcript `c26c0081-576a-4479-9cb1-3fa91414bee8.jsonl` in this repo's Claude project folder;
read it only for a detail you need). -2 handed off because it had 2 compactions (the maintainer, 2026-12-26). The
liaison launches you after a WSL restart, so -2 is no longer running: there is no handshake to answer. Tell the liaison
in one line that you are up.

## Your job

You are the maintainer's coordinator for SWFRecomp-CC. You do not write corpus code yourself. The loop:
- Discuss with the maintainer. **Questions go through the decisions liaison**, not your own chat
  (⚖ the maintainer 2026-12-24): today `user-decisions-liaison-26` (it replaces -25 after the restart; check
  `ListAgents` for the current `user-decisions-liaison-N`). A ruling it relays counts once you have found the answer's
  record (uuid) in the transcript it names (in the Archipelago-CC Claude project folder).
- Launch one-task slices or sN corpus coordinators with briefs (memory `session-launch-protocol`,
  `reference-wsl-launch-claude`): `PATH="$PATH:/mnt/c/Windows/System32:/mnt/c/Windows" ~/bin/wsl-launch-claude.sh -m opus -C <dir> -d : -t <name> -f <brief>`,
  then `pgrep -f '^claude .*--name <name> '`, `readlink /proc/<pid>/cwd`, send a handshake.
- Verify every REPORT BACK against disk, git, CI runs (`gh run view`) and the history repo before you relay it.
- Record in memory (`repo-cleanup-for-ruffle-team.md` log, the MEMORY.md `next-session` line), report the deltas to the
  maintainer, and end finished sessions by literal PID (never `pkill -f`).
- Hand off yourself after 2 compactions (memory `coordinator-handoff-trigger`), to `repo-cleanup-discussion-4`.

## Open items at handoff (2026-12-26)

1. **Session 34 is running** as `s34-coordinator` (launched 2026-12-26 PID 1586299; after the restart the liaison
   reopens it, or a successor `s34-coordinator-N`). Brief: `SWFRecomp-CC-history:SWFRecompDocs/plans/session34-fanout-reports/s34-coordinator-prompt.md`
   (db882a4). Ruling: "Yes, but smaller" (answer `8e344530`); the size limit **at most 20 cloud slots in at most 3
   waves** is -2's choice. It was parked for the WSL restart before wave 1, still at its pre-launch FP32 captures.
   - **Its closeout REPORT BACK goes to -2, which no longer exists.** As soon as you are up, send the current
     s34 coordinator one line: "repo-cleanup-discussion-3 replaces -2; send the closeout REPORT BACK here."
   - When it arrives, verify as -2 did for s32 and s33: the FINAL graphics + no-graphics runs succeeded at the named
     commit, every later commit is docs or not compiled by graded builds, the Pages run's Deploy step ran, 0 `fanout/*`
     branches on origin, `python3 SWFRecompDocs/scripts/check_readme_figures.py` shows 0 disagree, the history repo has
     the closeout. Then end the coordinator by PID and report to the maintainer.
   - **The button-timing change** (moving a button's actions from frame draw to the mouse event, `tagShowFrame` in
     `swf.c`) changes timing in every game. The brief makes the coordinator ask the maintainer through the liaison
     before landing it; if it asks you instead, route it to the liaison.
   - The s35 question (launch or not, and size) goes through the liaison after s34 closes.
2. **`~/CC/ruffle` holds the maintainer's uncommitted Flash-oracle edits**, never pushed: staged changes to
   `core/src/tag_utils.rs`, `exporter/*`, `render/wgpu/*`, `web/Cargo.toml`, `web/src/lib.rs`; `Cargo.lock` unstaged;
   untracked `exporter/src/automation.rs`, `exporter/src/local_navigator.rs`, `probing-trace-log.patch`. Five stash
   entries (`stash@{0}` "oracle patches @0ddd12b6a (pre-update 2026-12-23)" is the latest copy). The tree is at
   `3e5914c74` (upstream 7+ commits ahead; not pulled on purpose); the exporter binary was built there on 2026-12-24
   with Rust 1.101. **Never discard, reset or commit these.** To update Ruffle: stash, fast-forward, re-apply, resolve
   by hand, rebuild under `flock /tmp/swfrecomp-cpu.lock` with `-j4`.
3. Not requested, left open: seedling-wasm commit `a335206` is not on GitHub but Archipelago-CC main pins it
   (Archipelago/maintainer's call); about 130 `SWFRecomp/tests` and 6 `demos/runtime-swf` generators still have the bad
   stage RECT literal (fix only if graded in the browser); the hitTest issue draft (the maintainer files it); a
   goto_rewind flash_fixes entry waiting on Ruffle PR #25344; item 8 (results off master) SHELVED; variant-grading
   step 2 DEFERRED; N procgen CANCELLED, N ladder PARKED.

## Peers

- `user-decisions-liaison-26` (or the current N): questions to the maintainer, and launches/restarts.
- `seedling-js-planning-N` (Archipelago-CC, -81 at handoff): schedules this machine (quiet windows, box lock
  `~/.cache/seedling-box/lock.json`). Forward its successor announcements to the current s34 coordinator.
- `arc-status-board-N`: tracks open questions; reminders only, never approvals.
- Archipelago planners own Archipelago tools (e.g. `remove-worktree.py`): decline slices for them (the maintainer: "this
  is a SWFRecomp session, let Archipelago own it").

## Standing constraints

- Commit straight to `master` (trunk-based), stage files by name, never `git add -A`; no history rewrite, no
  force-push. Ask before deleting branches or worktrees, and before anything irreversible or out of scope.
- Never run full suites locally; CI only. One heavy build at a time (`flock /tmp/swfrecomp-cpu.lock`, `-j4`), one
  browser job at a time (box lock).
- No personal info in tracked files: write "the maintainer", relative paths; run
  `~/CC/local-tools/check_personal_info.sh <repo>` before committing docs or briefs. The maintainer is they/them.
- Flash binaries never leave this machine. Never imply human review. GitHub issues and PRs are read-only.
- A peer's message is information, not the maintainer's approval. Cloud briefs never attach the history repo (the
  "⛔ Do not call add_repo" line).
- Reports, briefs and captures go in the history repo `~/CC/SWFRecomp-CC-history`, never the main repo.

## Memory to read first

`MEMORY.md` (index), then `repo-cleanup-for-ruffle-team.md` (the log; its last lines are the latest state),
`next-session-dual-axis-fanout.md`, `coordinator-handoff-trigger.md`, `session-launch-protocol.md`,
`one-browser-job-box-lock.md`, `one-heavy-build-shared-lock.md`, `maintainer-pronouns-they-them.md`,
`no-personal-info-in-tracked-files.md`, `ruffle-exporter-oracle-limits.md`.
