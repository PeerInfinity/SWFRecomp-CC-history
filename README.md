# SWFRecomp-CC-history

> About 30 sessions of AI-agent working notes from developing [SWFRecomp-CC](https://github.com/PeerInfinity/SWFRecomp-CC) (fan-out reports, session briefs, status logs). This is not git history; the code is in SWFRecomp-CC.

The internal session history of [SWFRecomp-CC](https://github.com/PeerInfinity/SWFRecomp-CC): the working records
that the project's Claude Code sessions wrote while developing it. Nothing here is needed to build, run or test
SWFRecomp-CC; it is kept for provenance.

## Layout

Every file sits at **the same relative path it had in the main repo**, so an old citation such as
`SWFRecompDocs/plans/session28-fanout-reports/trace-provenance.md` resolves here unchanged. Main-repo files cite this
repo as `SWFRecomp-CC-history:<path>`.

| Path | What it holds |
|---|---|
| `SWFRecompDocs/plans/session{7..}-fanout-reports/` | One directory per corpus fan-out session: the coordinator brief, worker briefs and prompts, worker reports, the delivered and held patches, Flash/Ruffle oracle captures, fixtures and the coordinator tools of that session. |
| `SWFRecompDocs/plans/session9-graphics-setup-reports/` | The graphics-setup fan-out (session 9). |
| `SWFRecompDocs/plans/completed/` | Finished or superseded plans, each with its outcome. |
| `SWFRecompDocs/prompts/` | Kickoff briefs of the one-task ("ladder") sessions. |
| `SWFRecompDocs/status/` | Dated status logs and slice closeouts. |
| `SWFRecompDocs/deprecated/` | Superseded 2025 documentation. |
| `docs2/` | The tracked shell of the maintainer's local-only demo site (gallery `index.html`, `demo.html`, `catalog.json`, the `wasm-mp3-loading` demo), moved here 2026-11-28 (cleanup slice D1). In SWFRecomp-CC, `docs2/` is now wholly gitignored; copy these files into a local `docs2/` to bootstrap one. |

## Provenance

These files were moved out of the main repo on 2026-11-28 (repo-cleanup slice S1,
`SWFRecompDocs/plans/repo-cleanup-plan.md` in the main repo). The copy was checked byte-identical against the main
repo's `git ls-files -s` before the originals were removed. **The main repo's `git log` is the history of everything
here up to that date**; this repo's own log starts at the move. Files added later (fan-out reports written after the
move) are committed here directly.

The current state of the project lives in the main repo, not here: `SWFRecompDocs/plans/PROJECT_STATE.md`,
`SWFRecompDocs/plans/NO_GO_REGISTER.md`, and the playbooks and arc docs under `SWFRecompDocs/plans/`.

## Writing here (fan-out coordinators)

Future fan-out session directories (`SWFRecompDocs/plans/sessionN-fanout-reports/`) are created and committed in this
repo, not in the main repo. The procedure and tools are in the main repo under `tools/coord/` (start with its
`README.md`).
