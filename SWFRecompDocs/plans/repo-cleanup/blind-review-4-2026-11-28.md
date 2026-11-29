# First-impressions review: PeerInfinity/SWFRecomp-CC

Reviewer stance: a Ruffle developer with ~30 minutes, reading as a GitHub visitor. Snapshot reviewed:
`8bcb520428e7c2d73bb17e1011557c30394c55e7` (master as of launch). Sibling repos looked at only at their landing
pages. Nothing was built or run. Spot checks were made against a local Ruffle checkout at `0ddd12b6a`. That is the
same commit the project's attribution audit names. The perf comparison and corpus snapshot used `579a2cbbd`, so a
few test files may differ.

## 1. Verdict

This is a serious, unusually self-critical project, and the front door is much better than I expected for an
AI-agent-driven repo. The README says what the project is in one paragraph and lists its limitations honestly. It
separates "pass" from "matches Ruffle's own failures", and it even retracts an old "11x slower" perf claim in
public. The Ruffle attribution held up wherever I checked it: the ports are faithful, they are credited per
function, and the right MIT copyright text ships with them. As a Ruffle developer I'd come away curious and
mostly well disposed. Things go wrong one click past the front door. The repo is about 36,000 lines of agent plans
(`polish-sweep-arc.md` alone is 4,121 lines). Agent session shorthand (`s30 FINAL`, `eff`, `NG`, `rm`, `p4h`,
"the maintainer's ruling") leaks into docs that humans are sent to. A couple of the Ruffle comparisons are less
like-for-like than the headline phrasing suggests. No single issue is a deal-breaker. Together they make the
project look like a lab notebook with a well-written cover.

## 2. What I understood

**At 2 minutes.** It's an ahead-of-time recompiler that turns SWF bytecode (AVM1 and AVM2) into C, linked with a C
runtime, for native or WASM+WebGPU targets. It forked from LittleCube's SWFRecomp, which was inspired by N64Recomp.
It measures itself on Ruffle's test corpus, with real Flash Player 32 as the tie-breaker. It claims about 96% exact
trace passes on about 4,580 upstream tests, and 1.1–2.8x faster than Ruffle on five games on one machine. It's
developed by Claude Code sessions. I half-trusted the numbers, because the README hedges them so carefully
("rounded", "one machine", "not like for like", "retracted").

**At 30 minutes.** The corpus numbers are real and consistent with each other.
`ruffle-tests/results/RUFFLE_RESULTS_GRAPHICS.md` shows Upstream corpus **4420 / 4584 (96.4%)**, and
`RUFFLE_COMPARISON.md` adds up (4126 + 283 + 11 = 4420 pass, 130 `rm`, 34 fail). The headline is "pass against
the golden". A softer "effective" figure (pass + `rm`, about 99%) appears only in internal docs like
`PROJECT_STATE.md`.

The perf numbers come from a careful, documented single-rig A/B run. But the two sides are measured with
different instruments: our `__swfPerf.cpu` against a patched Ruffle's tick+render shim. Most of the big wins come
from a Flixel-specific native fast path, which the README admits.

The project's real product for a Ruffle dev might be `ruffle-tests/upstream-reports/`. It has 110 ready-to-file
reports where FP32 disagrees with a Ruffle golden. I verified one ("file these first") and it is correct.

Behind the front-door docs is a very large agent workspace. It is hard to navigate and full of internal jargon.

## 3. Findings

### Blocking (would put a Ruffle developer off)

1. **"We pass, Ruffle KF" is not always the same measurement as Ruffle's flag.** `ruffle-tests/verify_output.py:265-280`:
   *"The trace side is independent: it grades one canonical variant (resolve_expected_filename)."* For tests with
   per-version subtests, only the highest-version variant is graded. Example:
   `from_gnash/actionscript.all/Global-v5` has `fp9`/`fp10`/`fp11` subtests. `RUFFLE_COMPARISON.md:344` lists it
   as *"We pass, Ruffle KF"*, but Ruffle's `known_failure` covers all three variants (I confirmed Ruffle's own
   output differs on all three: 10/8/6 lines). The summary line *"Ruffle passes 4,139 (90.3%) by its own
   `test.toml` flags"* then sets a per-test flag against a per-variant pass. The comparison may well still favour
   SWFRecomp, but a Ruffle dev who spots this will discount the whole table. The table should say how many rows
   are single-variant grades and footnote them.

2. **The perf comparison uses different instruments on each side, and only the README's careful wording says
   so.** `tools/divergence/perf/RWK_AB_STATUS.md`: *"Ours is `__swfPerf.cpu`; Ruffle's is the shim's tick +
   render"*. Ruffle was a *"profiling web bundle … built with `CARGO_FEATURES=profiling`"* plus a local
   `ruffle-perf-shim.patch`. The FPS section says *"These are not the same quantity on the two sides. Ours runs
   the benchmark **uncapped**"*. All of that is disclosed, which is good. But the README sentence *"five AVM2
   games ran 1.1–2.8x faster than in Ruffle"* is the first speed fact a visitor reads, and four of the five games
   can't be reproduced by anyone else (commercial SWFs). A Ruffle dev will read that sentence as marketing until
   it says "on an instrumented build, frame-time metric, not reproducible except for Seedling".

3. **Stale, contradictory perf figures are still in tracked docs.** `tools/divergence/perf/RWK_AB_LOG_2026-07.md:664`:
   *"'2.8x faster than Ruffle' should be read as **1.51x** until someone re-derives it."*
   `SWFRecompDocs/plans/seedling-perf-compile-time-specialization.md:5`: *"~1.4× faster than Ruffle"*. The
   README's Seedling figure is 2.2x. The log is labelled historical, but anyone who greps "faster than Ruffle"
   gets three answers.

### Confusing

4. **Internal shorthand in the docs humans are pointed to.** `SWFRecompDocs/plans/PROJECT_STATE.md` (linked
   from README and GETTING_STARTED): *"Source: the s30 FINAL runs … **4890 eff** … passed in NG … Never quote
   these forward: re-read the newest results (memory `ci-baseline-must-be-read-fresh`)."* "memory" here means an
   agent memory file that doesn't exist in the repo. The GLOSSARY decodes `sN`, `rm` and fan-out, but not `eff`,
   `NG` or the memory references.

5. **The seedling-wasm landing page is written for agents, not visitors.** `seedling-wasm/README.md`: *"p4f plus
   the R4 boss REPORTS … deterministic boss draws (L57/L112), AP chests … tape v13 secondaries, botActivators and
   the checkpoint readout … (`sosave`)"*, *"`control` — the NEGATIVE arm"*, *"`docs/pin-policy.md` is the
   law"*. The top of the page (*"PLAY SEEDLING — the original game"*) is clear. Everything below it is opaque.

6. **The README oversells the Pages gallery.** The README table calls it *"Demo gallery | Small recompiled SWFs
   running as WebAssembly, with a side-by-side Ruffle view"*. The live page
   (https://peerinfinity.github.io/SWFRecomp-CC/, identical to `docs/index.html`) calls it *"Legacy demo gallery
   … frozen at their last build. They were not graded against Flash Player 32."* The README should match the
   page.

7. **The test count changes from page to page.** README: *"about 4,580 graded trace tests"*. GETTING_STARTED §5:
   *"The full corpus is more than 4,900 tests"*. PROJECT_STATE: *"4890 eff"*. All of them are explainable
   (upstream only, + regression, + effective), but a newcomer sees three numbers and no reconciliation.

8. **Agent workspace mixed into the test tree.** `ruffle-tests/tests/swfs/` tracks `_investigation/` (154 files
   under avm1, 85 under from_gnash), `_swfbridge/livetest/` (113 files) and `_rando/`, next to the downloaded
   upstream suites. GETTING_STARTED's last `--images` link points into
   `ruffle-tests/tests/swfs/_investigation/HEADLESS_SETUP.md`, so setup docs live in an "investigation" scratch
   area.

9. **Capture-evidence links in upstream reports all point to the same file.**
   `ruffle-tests/upstream-reports/avm1/goto_rewind_movieclip_replace.md`: *"[r1](…/output.txt) · [r2](…/output.txt)
   · [np1](…/output.txt) · [L1](…/output.txt) · [win1](…/output.txt)"*. Five "independent captures" link to one
   file. If you file this upstream, a Ruffle triager will click them and lose confidence in the report. (The
   finding itself is correct: Ruffle's `output.txt` has the extra `Child A frame 1` line, and
   `output.ruffle.txt` matches FP32.)

10. **Pages titled "Ruffle Display Editor".** `docs/injector/ruffle_editor.html` and `ruffle_inject.html` carry
    `<title>Ruffle Display Editor</title>` on the SWFRecomp-CC Pages site. They load the real Ruffle 0.8.0 from
    unpkg, so this isn't a fork, but a visitor could read the title as a Ruffle product. Something like
    "Display editor (running in Ruffle)" would avoid that.

11. **The `.claude/` directory and CLAUDE.md are on the front page.** The README explains them well (*"It is
    written for the agents"*). But `CLAUDE.md` is 14 KB, and `CONTRIBUTING.md` says nearly all work lands
    straight on `master` from agent sessions. That is honest, and it also tells an outside contributor there's
    no real review path for them.

### Polish

12. **About 36k lines of plans in `SWFRecompDocs/plans/`** (`polish-sweep-arc.md` 4,121, `graphics-fanout-playbook.md`
    1,809, `repo-cleanup-plan.md` 1,766, …). Most of it looks like history-repo material, and the history repo
    already exists for that.
13. **Debris in the tracked tree:** `tools/divergence/perf/coerce_class_memo_ab_2026-07-14.log`,
    `tools/browser-test/baseline-probes/dj_seed_from_url.patch`, `SWFRecompDocs/reference/ruffle-local-patches.patch`.
14. **About 7,300 commits, with CI results merged into `master`** (*"Merge remote-tracking branch
    'origin/ruffle-test-results'"*). The `_results/` directories make `git log` noisy. Commit subjects such as
    *"repo cleanup D3 rulings 6-9 (third blind review, D15)"* mean nothing to an outsider.
15. **`CONTRIBUTING.md`'s path table names `~/CC/...` defaults** (`~/CC/ruffle`, `~/CC/mtasc`, `C:\playwright\`).
    It is honest, but it shows that much of the tooling only runs on the maintainer's machine.
16. **Ruffle's own table credit isn't carried along.** `action.c:5804` credits Ruffle for `FLASH_PREMUL_FACTOR`,
    but drops Ruffle's pointer to the pdewacht gist that generated the table (`core/src/bitmap/bitmap_data.rs:113-117`).
    It's minor, but worth copying.
17. **`action.c` is 90,120 lines** and `avm2_display.c` is 22,737. That's not a docs problem, but it's the first
    thing a Ruffle dev sees on opening "the AVM1 VM core".
18. **`PROJECT_STATE.md` "As of 2026-11-27, after fan-out session 30"** is a day behind the README's 2026-11-28
    run, and it has its own differently computed suite totals (avm1 791 rows vs 795 in the results file).

### Things I checked that held up

- All relative links in README, GETTING_STARTED, CONTRIBUTING, THIRD_PARTY_NOTICES, ARCHITECTURE, GLOSSARY, the
  results/upstream-reports/flash_fixes READMEs and the Ruffle attribution README resolve (0 broken).
- External links resolved (HTTP 200): both Pages demos, the Seedling game page, CI run `46193817906`, the history
  scoreboard, the fresh-clone reports, the Dawn tarball, upstream SWFRecomp and Archipelago-CC. I could fetch the
  live pages but couldn't exercise them (no WebGPU here). The gallery page I fetched is byte-identical to
  `docs/index.html`.
- `decimal_shift` (`action.c:74066`) is a faithful port of `core/src/avm1/value.rs:596`, including the
  `i32::MIN` guard, and it is credited.
- `FLASH_PREMUL_FACTOR` (`action.c:5808`) is identical to Ruffle's table and credited.
- The WGSL shader ports in `render_webgpu.c` name their `render/wgpu/shaders/...` sources.
- `SWFModernRuntime/third_party/ruffle/LICENSE-MIT.txt` carries Ruffle's exact copyright line (*"Copyright (c)
  2018-2022 Ruffle LLC … and Ruffle contributors"*). The h263-rs and rust-flash-lso ports have their own licence
  files.
- The upstream report for `avm1/goto_rewind_movieclip_replace` checks out against Ruffle's files.

## 4. Top 10 fixes, ranked

1. In `RUFFLE_COMPARISON.md`, mark rows where only one of several per-version subtests was graded, and either
   grade all variants or leave those rows out of the "We pass, Ruffle KF" and "Ruffle passes 90.3%" counts.
2. Reword the README speed bullet to state up front that the two engines are measured with different
   instruments (our `__swfPerf.cpu` against a shim-patched, profiling-built Ruffle) and that only the Seedling
   result can be reproduced.
3. Delete or prominently supersede the stale "1.51x" and "~1.4x" Ruffle comparisons so the repo has one current
   perf figure.
4. Fix the upstream-report generator so each capture link (r1, r2, np1, L1, win1) points to its own archived
   capture, before anything is filed with Ruffle.
5. Rewrite `PROJECT_STATE.md`'s header and §1 for humans: no `eff`/`NG`/`s30 FINAL`, no references to agent
   memory files, and totals that match the results file.
6. Move `SWFRecompDocs/plans/*-arc.md`, the playbooks and the `_investigation/` trees to the history repo, and
   keep only the current plan and the NO_GO register in the main repo.
7. Split the seedling-wasm README into a plain "Play" section for visitors and a separate maintainer doc for the
   build roles and pin policy.
8. Make the README's "Demo gallery" row match the live page: legacy, frozen, not graded.
9. Give each place that reports a test count (README, GETTING_STARTED, PROJECT_STATE) the same one-line breakdown
   of the total, for example 4,584 upstream + 347 regression = 4,931.
10. Rename the "Ruffle Display Editor" pages so they can't be mistaken for a Ruffle product.

## 5. What was good

- **The README is honest.** It retracts the "11x slower" claim, says *"`ruffle_matched` is **not** a Flash pass"*
  and *"These are one machine's numbers"*, and calls the Flixel fast path *"not like for like"*. Few projects
  write that about themselves.
- **The attribution was done properly.** There is a per-function table (165 rows) with kind, Ruffle path and
  commit, a "unattributed before the audit" column owning up to past gaps, and the correct licence text. The
  ports I spot-checked match.
- **The approach to Ruffle is respectful and actually useful.** Ruffle's tests are the instrument, FP32 is the
  judge, the disagreements are written up publicly, and reports aren't auto-filed (*"held for the maintainer to
  file in person"*). The four "strong" upstream reports look worth filing.
- **GETTING_STARTED is concrete.** It gives exact apt packages, a pinned and checksummed Dawn download, the
  expected output, and a dated fresh-clone verification table.
- **ARCHITECTURE §5** ("Main differences from Ruffle's design", including *"Costs of the design that a Ruffle
  developer will notice"*) is exactly the page a Ruffle dev wants.
- **The swfrecomp-browser and history landing pages** each say in one line what the repo is and how it relates
  to the main one.
