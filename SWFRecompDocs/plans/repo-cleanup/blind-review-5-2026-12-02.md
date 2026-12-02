# First-impressions review: PeerInfinity/SWFRecomp-CC

Reviewer stance: a Ruffle developer with about 30 minutes of curiosity. Snapshot reviewed:
`cb71dcb987dd7032ca052a5991b4c127ff4297a7` (master, 2026-12-02). Sibling repos looked at only on their landing pages:
`seedling-wasm`, `swfrecomp-browser`, `SWFRecomp-CC-history`. Nothing was built or run. Ruffle claims were checked
against a local Ruffle checkout.

## 1. Verdict

This is a serious, unusually candid project. It is an ahead-of-time AVM1+AVM2 → C recompiler that uses Ruffle's test
corpus as its yardstick, and it treats Ruffle better than most downstream projects do. The front door (README,
GETTING_STARTED, ARCHITECTURE, GLOSSARY) is clear. The AI-authorship disclosure is up front and honest. Ruffle-derived
code is attributed per function with source paths, and the four ports I spot-checked are accurate. The Ruffle comparison
says plainly that it is "not a head-to-head run". What would put me off is that **the README's headline table is stale
and flattering**. It still says "about 96%" pass and "under 1%" failing. The live table it links to says 93.5% and 2.3%,
and the project's own PROJECT_STATE says 93.7%. Test totals also disagree across the front-door docs (4,931 vs 5,073 vs
5,083). After that, the next problem is weight: a repository whose own clean-up has produced a 2,551-line plan, 25 "moved"
stubs, 15 MB of tracked CI output, and a commit log in which "§27 R6 closeout" is a typical message. The project is good
enough that these are worth fixing. They are not reasons to dismiss it.

## 2. What I understood

**At 2 minutes (README only).** It is a static recompiler for SWF (AVM1 and AVM2) to C, built natively or with
Emscripten to wasm and WebGPU. It is forked from LittleCube's SWFRecomp, and it measures itself on Ruffle's
`tests/tests/swfs` corpus, with a real Flash Player 32 projector as the tie-breaker. It is almost entirely written by
Claude Code sessions with little human review, and it says so in the third paragraph. The audience is half "Flash
preservation people" and half the maintainer's own Archipelago randomizer work (Seedling). My trust in the headline
claims was moderate. The hedging is excellent ("ruffle_matched is not a Flash pass", "this corpus is the development
target, not a held-out benchmark", "one machine's numbers", a retracted "11x slower" figure). The perf claim is hedged
well enough that I believed the *shape* of it: 2.2x on Seedling, with most of the Flixel-game gap coming from a
fingerprint-gated native quadtree. The percentages were the only thing that later failed a check.

**At 30 minutes.** The pipeline: SWF → `SWFRecomp` (C++) → `RecompiledScripts/*.c`, `RecompiledTags/*.c` and
`RecompiledABC/` → compiled with `SWFModernRuntime` (C) → a native binary or a `.wasm` page. The test harness
(`ruffle-tests/verify_output.py`) downloads Ruffle's corpus at run time with a sparse checkout, overlays 98 FP32-verified
golden corrections (`flash_fixes/`), and grades trace output line by line. It labels rows pass / `ruffle_matched` (every
diff is one Ruffle's `output.ruffle.txt` shares) / fail. CI is manually dispatched, sharded, takes about 14 h, and
commits its results back to master. There is a lot of tooling around an FP32 oracle and a queue of 108 "upstream
reports" for Ruffle, of which the project itself rates exactly one as a strong, unfiled trace finding. History and agent
working notes were moved to a separate repo in late November, and the main repo now carries stubs pointing there.

## 3. Findings

### Blocking (would put a Ruffle developer off)

**B1. README headline percentages are stale and overstate the result.**
`README.md` "Headline results":
> `| Pass: the trace matches the golden exactly (rule below) | about 96% |` … `| Failing | under 1% |`

The same section says the corpus is "4,726 graded trace rows". `SWFRecompDocs/plans/PROJECT_STATE.md` gives "Of the
4,726 upstream rows, 4,426 (93.7%) pass, 200 … `ruffle_matched`, and 100 fail" (2.1%). The live
`ruffle-tests/results/RUFFLE_RESULTS_GRAPHICS.md` reads "**Upstream corpus** … 4424 | 199 | 111 | 4734 | **93.5%**",
which is 4.2% rm and 2.3% fail. Cause: `git log -L` shows the 96% / <1% lines date from the 4,584-row denominator. The
2026-11-28 variant-grading change added 142 rows, 66 of them failing, and updated the row counts in the paragraph above
the table but not the table itself. The caveat "expect the table to differ from them by a few tests" doesn't cover a 2.5-point
gap and a fail rate more than double the stated one. For a project whose whole pitch is careful measurement, this is the
first number a skeptic checks.

**B2. Test totals disagree across the front-door docs.**
- `README.md`: "4,726 upstream + 347 regression = 5,073 rows", and it says the total "moved … from 4,931".
- `GETTING_STARTED.md` §5: "The full corpus is 4,584 upstream + 347 regression = 4,931 tests (as of 2026-11-28)".
- `SWFRecompDocs/ARCHITECTURE.md` §4: "(4,584 upstream + 347 regression = 4,931 tests as of 2026-11-28)".
- Live table: "4734 … 5083", with regression at "348 | 0 | 1 | 349", while the README says regression has "all of its 347 fixtures pass".

The README and PROJECT_STATE were updated for variant rows; GETTING_STARTED and ARCHITECTURE were not. All of them say
"as of 2026-11-28", so a reader can't tell which is current. (`SWFRecompDocs/plans/repo-cleanup-plan.md:1780` even
records a ruling that "4,584 upstream + 347 regression = 4,931, everywhere visitors read". That ruling was then
overtaken without a sweep.)

**B3. The "we vs Ruffle" summary invites an unfair reading, despite the caveats.**
`ruffle-tests/results/RUFFLE_COMPARISON.md`: "**We pass 4,424 of 4,734 (93.5%)** … **Ruffle: 4,148 (87.6%) by
known_failure flags.**" The page does say the Ruffle figure counts flags rather than a run, and that the corpus is the
project's training target. Still, putting the two percentages next to each other compares a run graded against goldens
this project partly rewrote (98 `flash_fixes` entries, an `ignored_tests.txt`) with Ruffle's own bookkeeping of open
bugs. A Ruffle developer will read it as a scoreboard. Either run Ruffle's test runner on the same snapshot or drop the
Ruffle percentage and keep the per-test cross-tab, which is the genuinely useful part.

### Confusing

**C1. Stubs and pointers: the clean-up is visible as clutter.**
25 tracked files are "Moved" stubs: `SWFRecompDocs/{status,prompts,games,deprecated}/README.md`,
`plans/completed/README.md`, `plans/flash-oracle-captures/README.md`, `plans/moved-to-history.md`,
`ruffle-tests/tests/swfs/*/_investigation/MOVED.md`, and the one-line "Moved to …" files such as
`ruffle-tests/tests/swfs/_investigation/HEADLESS_SETUP.md`. Each one makes sense on its own. Together they make a
visitor browsing the tree hit dead ends on most directory clicks. `SESSION_START_GUIDE.md` in
`avm1/_investigation/` says it moved to `_investigation/SESSION_START_GUIDE.md`, which is a second hop. Directories
whose only content is a stub could simply be deleted, with `moved-to-history.md` as the single index.

**C2. Stale status files kept in place.**
`ruffle-tests/tests/swfs/avm2/_investigation/CURRENT_STATUS.md`: "Last updated: 2026-07-30 … corpus **4062 / 4421
(91.9%)**". `avm1/_investigation/CURRENT_STATUS.md`: "Last updated: 2026-07-29 … corpus **3939 → 3950/4420**". These
are kept deliberately because `CLAUDE.md` names them (`repo-cleanup-plan.md` ruling D17g), but a visitor sees a file
called CURRENT_STATUS with four-month-old numbers. Add a one-line banner or rename them.

**C3. Internal shorthand leaks into the places visitors actually see.**
The commit log: "docs(repo-cleanup): §27 R6 closeout (swfrecomp-browser release 6 e410185 on 5e885dc74)", "W1b
closeout — seedling-wasm 51e1e57 licenses/ (§25)", "repo-cleanup S8: stubs, re-cites and closeout (D17, plan §21)".
`moved-to-history.md` says "The rule for what stays here is D17a". The Ruffle attribution README justifies the licence
choice with "the maintainer's ruling of 2026-11-28, recorded in … `repo-cleanup-plan.md` §12". `GLOSSARY.md` decodes
the *categories* (D-numbers, slices, §N) honestly. Still, "D17a" or "R6" sends you into a 2,551-line plan to learn what
it was. In the attribution README, just say "used under the MIT option".

**C4. The repo-cleanup plan has become one of the largest docs in the repo.**
`SWFRecompDocs/plans/repo-cleanup-plan.md` is 2,551 lines and is linked from `SWFRecompDocs/README.md` "Start here →
Plans" and from the Ruffle attribution page. Of the 42 commits since 8bcb52042, 15 are clean-up closeouts and 11 are
CI result commits or merges. The meta-work of tidying the repo is now a large share of what a visitor sees changing. It
belongs in the history repo once each slice closes.

**C5. The seedling-wasm landing table is undecodable to outsiders.**
`seedling-wasm/README.md`: "`seedling_bot_ap_p4h` | the current bot build — p4g plus deterministic boss draws
(L57/L112), AP chests that are Solid and open from below, tape v13 secondaries, botActivators and the checkpoint
readout … (`sosave`)". The top of the page is good: "PLAY SEEDLING — the original game", with credit to the author and
the Unlicense. Everything below the first row is Archipelago-internal. Move the bot builds into a "For maintainers"
section.

**C6. `ruffle_matched` folds into "Effective", which then gets quoted.**
`RUFFLE_RESULTS_GRAPHICS.md` defines rm as "**not** a Flash pass", then gives an "Effective" column (97.7%) that counts
it. The README avoids Effective, which is good, but the generated tables lead with it in bold. From a Ruffle point of view,
"we fail the same way Ruffle fails" is useful triage data, not a score.

**C7. Generated CI output tracked on master.**
297 `_results/` files (≈15.7 MB, including `results_previous.json`, `results_graphics_previous.json` and so on) under
`ruffle-tests/tests/swfs/*/` are rewritten by every CI run and merged into master. The README also says "The mirrored
test corpus is not stored in this repository", yet 2,243 files live under `ruffle-tests/tests/swfs/`. Most are the
project's own `regression/` suite and results, but the path looks like the mirror. Keep only the summary tables on
master and leave the per-test JSON on the `ruffle-test-results` branch.

**C8. 108 "upstream reports" when one is strong.**
`ruffle-tests/upstream-reports/README.md`: "**108 reports** … strong (1) … known upstream (1) … host-dependent or
trivial (36) … image (70)". Alongside a 1,645-line `RUFFLE_VS_FLASH_DIFFERENCES.md`, that looks like a large list of
Ruffle bugs. The project's own triage says it is mostly host differences and image goldens. The restraint is right:
nothing is filed in bulk, and the strong report goes first. But lead with "one clear finding, one already known
upstream", not with 108.

### Polish

- **P1.** A misplaced comment in `SWFModernRuntime/src/actionmodern/action.c:74203`. The "Flash-compatible double-to-string formatting /
  Differs from C's %.15g" header sits above `decimal_shift`, not above `flash_format_double`.
- **P2.** `action.c` is 90,319 lines. Ported functions are hard to find without the attribution table's grep hints.
  The attribution table helps, but a Ruffle developer trying to review a port will feel this.
- **P3.** `SWFModernRuntime/third_party/ruffle/LICENSE-MIT.txt` prepends a six-line explanatory preamble to Ruffle's
  MIT text. It's harmless and the copyright line is exact, but keep the licence file verbatim and put the explanation
  in the README beside it.
- **P4.** `tools/divergence/perf/RWK_AB_STATUS.md` records running the commercial Robot Wants SWFs with
  `SWF_URL=http://www.maxgames.com/test.swf`, which is a sitelock spoof. That's fine for local measurement, but a reader may
  wonder. One sentence on why would help.
- **P5.** `.claude/pipeline-handoff.md` and `CLAUDE.md` ("**Autonomous commit / push / CI is authorized**") are
  visible at the root. The README explains why they exist, which is the right call. A human-first note at the top of `CLAUDE.md`
  ("instructions for this repo's agents; humans see README") would stop visitors reading it as docs.
- **P6.** The GETTING_STARTED "Last fresh-clone check" is dated 2026-11-28 at `d62ed2bd0`. That's fine, but it's worth
  re-running after the recent `verify_output.py` changes (+160 lines since then).
- **P7.** The README's run link `46193817906` is for 2026-11-28, while the results tables are for run `46943013109`
  (2026-12-02). Link the table, not a fixed run, or update both together.

## 4. Top 10 fixes, ranked

1. Regenerate or rewrite the README headline table from the current results (≈93.5% pass, ≈4% rm, ≈2% fail upstream), or better, generate it in CI so it can't drift.
2. Use one corpus-total sentence and sweep it into GETTING_STARTED §5 and ARCHITECTURE §4 (currently 4,931 there vs 5,073/5,083 elsewhere), or drop exact totals from prose and link the table.
3. In `RUFFLE_COMPARISON.md`, remove the "Ruffle 87.6% by flags" headline percentage, or replace it with an actual Ruffle test-runner result on the same snapshot.
4. Delete directories whose only file is a "Moved" stub, and keep `moved-to-history.md` as the single index of what moved.
5. Move `repo-cleanup-plan.md` (2,551 lines) to the history repo, and stop linking it from "Start here" and from the Ruffle licence page.
6. Banner or rename the July-dated `*/_investigation/CURRENT_STATUS.md` files so they don't present as current.
7. Lead the upstream-reports page with "1 strong, 1 already known upstream", and describe the other 106 as host, trivial or image differences, not as reports.
8. Stop tracking per-test `_results/*.json` (≈15.7 MB, rewritten each run) on master, and keep only the summary tables.
9. Write commit subjects a visitor can read (say what changed, and put codes like §27/R6/D17 in the body), especially for docs commits.
10. Move the bot and Archipelago builds on the seedling-wasm landing page under a maintainers heading, and keep "play the original game" as the page.

## 5. What was good

- **Honesty up front.** The AI disclosure, "Manual review is light … Treat any file here as unreviewed", the
  corpus-as-training-target caveat, and the retracted 11x claim are better than most human-written projects manage.
- **Ruffle attribution is real.** `SWFModernRuntime/third_party/ruffle/README.md` lists 165 items with Ruffle paths,
  flags code that was "unattributed before the audit", and ships Ruffle's MIT text with the exact copyright line. My spot-checks
  matched Ruffle line for line in structure: `decimal_shift` and `f64_to_string` (`core/src/avm1/value.rs:596/627`, the
  cited line range is right), `clamp_to_i32` (`core/src/avm1/clamp.rs`), and `PASS_SCALES`
  (`swf/src/types/blur_filter.rs`). Each carries a source comment.
- **A respectful tone toward Ruffle.** "Ruffle … is the Flash emulator that actually preserves Flash content today."
  Golden disputes require an FP32 capture ("Neither our own output nor reasoning alone counts"). Retracted claims move to
  `RUFFLE_VS_FLASH_RETIRED.md`, and nothing is auto-filed on Ruffle's tracker.
- **The front-door docs are good.** GETTING_STARTED has exact commands, expected output, timings and a pinned Dawn
  tarball with sha256. ARCHITECTURE §5 is a fair Ruffle-vs-this comparison table that includes the costs. GLOSSARY
  decodes the jargon honestly. No relative links in the front-door docs are broken (I checked every `.md` link; the
  only 16 broken ones are in vendored third-party docs and two Archipelago plans).
- **Live pages respond.** The project site, the in-browser recompiler (both copies) and the Seedling game page all
  returned HTTP 200. I couldn't exercise WebGPU or JSPI from a terminal, so I can't say they *run*.
- **The sibling repos explain themselves.** The `swfrecomp-browser` and `SWFRecomp-CC-history` landing pages each say
  in one blockquote line what they are and that the code lives in SWFRecomp-CC.
