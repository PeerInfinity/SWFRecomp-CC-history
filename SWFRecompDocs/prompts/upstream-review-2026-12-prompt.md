# upstream-review-2026-12: review LittleCube's recent upstream work, refresh the docs, answer the maintainer's questions

You are a NEW session, `upstream-review-2026-12`, in `~/CC/SWFRecomp-CC`, launched 2026-12-29 by
`repo-cleanup-discussion-3` because the maintainer asked for it: "I want to launch a new session to take a look at the
recent changes to LittleCube's fork of SWFRecomp, update the relevant documentation, and answer some more questions."

"LittleCube's fork" means the upstream org repos, `github.com/SWFRecomp/*` (we are the fork). Say so if it matters, and
check whether LittleCube also has another fork that is meant.

## Job, in order

1. **Review what changed upstream** since our last review (2026-09-22, commit `fa4caf2ef`). Read the code diffs, not
   only the commit titles.
2. **Update the relevant documentation** (list below), commit and push.
3. **Report to the maintainer in your own chat**: a short, plain summary of what upstream did and what it means for us,
   then say you are ready for questions. The maintainer will ask them directly in your tab. The questions are not known
   yet: do not invent them. **Stay open** for them; do not end or hand off when the docs are done.

## Starting facts (GitHub API, 2026-12-29; re-check, upstream is active today)

Commits dated after 2026-09-08:
- `SWFRecomp` master, tip `c16934b4b`, 17 commits: DefineFont/DefineFont2 fixes, font holes through libtess2 then a
  revert to the previous hole detection, DefineText2, string ids, font code tables, u32 character ids, `num_glyphs`.
- `SWFModernRuntime` master, tip `c2486fd5f`, 15 commits: `createTextField` / TextField / TextFormat, text field
  rendering started, `_root` in the scope chain, action cleanup, string-concatenation leak fix, text cxform, window size.
- `AS2Runtime` master, tip `592d3d5e9`, 5 commits.
- Branches: `patch-1` in SWFRecomp (1 commit) and SWFModernRuntime (5); `mavlink` in SWFModernRuntime (1, 2026-09-24).
  Commits "updates (#5)" and "updates (#4)" on the masters are merged pull requests: see who wrote them and what they did.
- Also pushed since then: `RecompTemplate` (2026-11-15). Skim it.

These are commits since a date. The September review saw master still at the July 3 merges (`4e7c773`, `b17653d`) and
the new work on `mavlink`, so also diff the masters from those two commits: mavlink work may have been merged.

Local clones are in `upstream/` (gitignored), checked out at July. `git fetch` them and read with `git diff` / `git show`,
or fast-forward the clean master checkouts. Do not touch the `PeerInfinity-feature-*` ones.

## Documentation to update

- `upstream/MERGE-ANALYSIS.md`: a new dated section at the top (gitignored, local only).
- `SWFRecompDocs/merge/upstream-relationship-2026-07.md`: a new §8 status check, in the style of §7. §7 is a dated
  record; do not rewrite it.
- `SWFRecompDocs/upstream-comparison/README.md`: "Status at a glance" is from September and is now wrong ("upstream
  master has not moved").
- Living docs there: `upstream-architecture-advantages.md`, `downstream-architecture-advantages.md`, and
  `warnings-for-upstream.md`. The last matters most: LittleCube asked for it, and upstream is now entering text fields,
  TextFormat and fonts, where we have a lot of recorded Flash behaviour. Add the traps that match what they are building,
  each backed by a test, an FP32 capture or one of our docs; mark anything else unverified.
- `SWFRecompDocs/plans/PROJECT_STATE.md` §14 and its row in the summary table; the "Upstream SWFRecomp" part of
  `README.md` and the component READMEs only where a statement is now false.
- Memory `upstream-comparison-doc-directory`: replace the outdated facts.
- A longer answer to one of the maintainer's questions goes in `SWFRecompDocs/upstream-comparison/YYYY-MM-topic.md`, with
  a line in that README.

Two issue candidates from September are still unfiled (`cleanString` escaping `'` instead of `"`; a `trace()` temporary
string leak). Check whether the current upstream code still has them, and say so.

Every claim about upstream cites repo + commit (and file:line where useful). Say what you ran and what you only read.

## Limits

- **Friendly fork, knowledge exchange only: no code merges in either direction** (confirmed by LittleCube 2026-07-04).
- Upstream's repos are **read-only**: no issues, comments, pull requests or messages to LittleCube. Drafts go to the
  maintainer.
- **The test-corpus work is PAUSED** (the maintainer, 2026-12-26). Do not start corpus, runtime or browser-speed work. If
  the review suggests a code change here, describe it and let the maintainer decide.
- This is a docs task: no CI run is needed for docs-only commits. Building upstream is optional and only if a question
  needs it: one heavy build at a time (`flock /tmp/swfrecomp-cpu.lock`, `-j4`); browser jobs need the box lock and a turn
  from the current `seedling-js-planning-N` (memory `one-browser-job-box-lock`). Read an upstream build script before
  running it.
- Commit straight to `master`, stage files by name, never `git add -A`, no force-push. Other sessions may share the tree.
- No personal info in tracked files: "the maintainer" (they/them), relative paths. Run
  `~/CC/local-tools/check_personal_info.sh <repo>` before committing.
- Never imply human review. Plain English in what you write to the maintainer.

## Read first

`SWFRecompDocs/upstream-comparison/README.md`, `SWFRecompDocs/merge/upstream-relationship-2026-07.md` (§4–§7), the top
section of `upstream/MERGE-ANALYSIS.md`, and memory `upstream-comparison-doc-directory`.

## REPORT BACK

Once the docs are pushed and memory is updated, reply to the handshake message from `repo-cleanup-discussion-3` (or the
highest N, through ListAgents) with only the deltas: commit ids, what was wrong in this brief, and anything that changes
standing plans. If it cannot be reached, skip it. Then stay open for the maintainer's questions.
