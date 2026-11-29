# First-impressions review: PeerInfinity/SWFRecomp-CC

Reviewed at `9fb4b4ea375c27b03c72291b26a2e50deecf5d89` (master, 2026-11-28), from the point of view of a Ruffle
developer with about 30 minutes. Sibling repos: landing pages only. I didn't build or run anything. Claims were
checked against the repo's own result files and a local Ruffle checkout at `0ddd12b6a`.

## 1. Verdict

This is a serious, unusually self-critical project. It recompiles SWF bytecode to C and runs the result through a C
runtime, natively or as WASM on WebGPU, and it grades itself on Ruffle's test corpus. The headline numbers hold up
against its own CI tables. The README is upfront about what the numbers don't mean (`ruffle_matched` "is not a Flash
pass", the Flixel fast paths, a retracted "11x slower" figure). Ruffle is credited properly: there is a per-function
attribution table, every row I spot-checked matched Ruffle's source, and the MIT licence text ships with the code.
Little here would put a Ruffle developer off. What does get in the way is volume. Once you go past the three
"for people" documents, you are reading AI-agent working notes (slices "A1", "B1", "D12a", "s28 w2-loaded-shell-land-E",
"p4g"). Some performance claims point at demos and raw data that aren't public. 110 "ready-to-file" reports
against Ruffle's goldens have been written and none filed. Some of them are environment-dependent or trivial, and
filing all 110 unsorted would be a burden on Ruffle's tracker.

## 2. What I understood

**At 2 minutes.** It's an ahead-of-time SWF→C compiler (AVM1 and AVM2) with a C runtime. It forked LittleCube's
SWFRecomp, which was inspired by N64Recomp. The target is Flash Player 32 behaviour, and Ruffle's test corpus is the
yardstick, corrected by real FP32 captures. It's for people who want specific, known SWFs (games) to run natively or
in a browser without an interpreter. It isn't a general Flash player: every loaded SWF has to be compiled in. The
README says so on screen 2, which earned my trust early. It's developed mostly by Claude Code sessions. I was
sceptical of "~96% pass" until I saw the definition of a pass and that `ruffle_matched` is split out.

**At 30 minutes.** The numbers reconcile. `RUFFLE_RESULTS_GRAPHICS.md` shows 4,420/4,584 upstream passes (96.4%).
`RUFFLE_COMPARISON.md` splits the other 164 into 130 `rm` and 34 output mismatches, which matches the README's "~3% /
under 1%". `ARCHITECTURE.md §5` is a fair, non-defensive comparison with Ruffle's design. The Ruffle-derived code
is mapped row by row, and the ports I checked are faithful. Where it falls down is pass rate by suite: gnash
`misc-ming.all` passes 69.4% and `actionscript.all` 79.4%. The "under 1% failing" headline is true only because
most of the rest is `rm`. Also, the corpus is the development target (≈30 "fan-out" sessions aimed at its failing
rows), so 96% is a training-set score, not held-out evidence of Flash compatibility. The project never claims
otherwise, but it never says so outright either.

## 3. Findings

### Blocking (would put a Ruffle developer off)

1. **110 upstream reports that "disprove" Ruffle goldens, none filed, quality uneven.**
   `ruffle-tests/upstream-reports/README.md`: "**Nothing has been filed upstream yet.** The reports are ready to file".
   Some are strong. Others are fragile:
   - `avm1/mcl_target_png.md` claims Flash fires `onLoadProgress` twice, but the same report says "Linux FP32 adds one
     more per 4096-byte read (host I/O artifact)". That is host-dependent loading behaviour, not a disproved golden.
   - `avm1/watch_recursion_swf6.md` comes down to one trailing space (`'  o2.prop: '`). I checked
     `tests/framework/src/runner/trace.rs:202`: Ruffle compares exactly, and Ruffle's own `output.ruffle.txt` already
     has the space, so the golden really is wrong. But it's trivial, and the test is `known_failure` anyway.

   Seventy of the 110 are image rows. Dumping 110 issues on Ruffle at once would be unwelcome. Never filing them makes
   "Ruffle's golden is wrong" a one-sided public claim. Ruffle developers would object to either extreme.
2. **The performance headline points at things a visitor can't see or reproduce.** `README.md:29`: "the five demo
   games run 1.1–2.8x faster than in Ruffle … See [Live demos]". Live demos has one game (Seedling). The other four
   (Robot Wants Kitty/Puppy/Fishy, Ice Cream) aren't published or committed. `tools/divergence/perf/RWK_AB_STATUS.md:15`:
   "Raw outputs (not committed): `/mnt/c/playwright/pb_2026-11-28/`". That file also names a sitelock-spoof URL
   (`SWF_URL=http://www.maxgames.com/test.swf`) for commercial games. It's one rig, and the Ruffle side is a
   profiling-shim build (`ruffle-perf-shim.patch`). The README does hedge ("one machine's numbers"), but "faster than
   Ruffle" in bold, near the top, with no public evidence, is what a Ruffle developer will remember. (Credit where due:
   it says the 2.1–2.8x is mostly the Flixel quadtree replacement.)

### Confusing

3. **Internal shorthand leaks into docs meant for people.** The README says the people docs are README,
   GETTING_STARTED and ARCHITECTURE, but you hit agent process jargon one click further in:
   - `SWFModernRuntime/third_party/ruffle/README.md`: "decision D12a", "the A1 audit";
   - `RUFFLE_COMPAT_TWEAKS.md`: "Evidence status (B1, 2026-11-28)";
   - `ignored_tests.txt`: "s17 wave-2 `tooling-hygiene`, trace board T9 / §5";
   - `PROJECT_STATE.md`: "memory `ci-baseline-must-be-read-fresh`", which points at an agent memory outside the repo.

   `GLOSSARY.md` exists and helps. But a glossary entry that reads "Slice D1 and decision D1 are different things;
   the context tells them apart" is a sign the naming has got out of hand.
4. **The seedling-wasm landing page is written for its own tooling, not visitors.** It's fine at the top ("PLAY
   SEEDLING — the original game"). Then the build table reads "p4f plus the R4 boss REPORTS … tape v13 secondaries,
   botActivators … (`sosave`)", "driven by name only where `check-seedling-wasm-pins.mjs` row (j) declares it".
   Archipelago-CC, the real consumer of both sibling repos, is never explained in the main README.
5. **The capture evidence lives in another repo, under session-path names.** Reports cite
   `SWFRecomp-CC-history:…/session28-fanout-reports/w1-local-oracles/w2-loaded-shell-land-E/mcl_target_png.win.txt`.
   A Ruffle maintainer asked to accept a golden change would want the capture next to the report, not three
   directories deep in a notes archive.
6. **The pass/rm split isn't on the headline results page.** `RUFFLE_RESULTS_GRAPHICS.md` has Pass/Total and a
   "Failure Breakdown" whose only column is `output_mismatch` (34 in total). The 130 `rm` rows appear on neither, so
   the numbers don't add up until you find `RUFFLE_COMPARISON.md`.
7. **The Ruffle comparison counts flags, not a run.** `RUFFLE_COMPARISON.md`: "Ruffle passes 4,139 (90.3%) by its own
   `test.toml` flags" and "We pass **283** tests that Ruffle marks known_failure". `known_failure` tests are a
   self-selected list of open Ruffle bugs, and 38 goldens here were swapped for FP32 captures. The comparison is fair
   as stated, but readers will take it as a head-to-head. A sentence saying why it isn't would help.
8. **Paths for one machine in the newcomer guide.** `GETTING_STARTED.md` "Paths outside this repo" lists
   `~/CC/Archipelago-CC`, `~/CC/mtasc`, `C:\playwright\`, `/tmp/ruffle_n`, `~/CC/newgrounds`. It also warns that "The
   tarball's own `MANIFEST.txt` suggests `~/CC`". A newcomer doesn't need any of this to pass the five-minute test,
   and it reads as one person's workstation.
9. **The gallery front page leads with legacy content.** The Pages site works (HTTP 200; I couldn't run WebGPU). Its
   catalogue and opcode table are "built from the project's early hand-written test suite … frozen … not graded
   against Flash Player 32", and "Runtime SWF Injection" is offered without explanation. The live demo for the
   current state, Seedling, lives in another repo.

### Polish

10. **Very large single source files.** `SWFModernRuntime/src/actionmodern/action.c` is **90,120 lines**, and
    `avm2_display.c` 22,737. Contributors and reviewers will struggle, and it doesn't match ARCHITECTURE's tidy
    module map.
11. **Inconsistent size for the in-browser clang.** The README says "110.7 MB", the recompiler page says "~100 MB
    download the first time".
12. **Clutter in the harness directory.** `ruffle-tests/` root has `_eq_tas/`, `_rwk_tas/`, `verify_output_keep.py`
    next to `verify_output.py`, and `recompiler_ab_sweep.sh`. `ignored_tests.txt` has 9 entries under about 30 lines of
    prune-history comments. The root `.gitignore` is 13.5 KB.
13. **The seedling-wasm licence is by pointer.** The README says the `.wasm` "also contains the runtime …
    Their terms and licence texts are in SWFRecomp-CC on `master`". The wasm includes Ruffle-derived MIT code, and MIT
    asks for the notice to go *with* copies. swfrecomp-browser does this right (`licenses/ruffle-MIT.txt`);
    seedling-wasm should copy that `licenses/` folder.
14. **The CLAUDE.md at the root is agent policy for this repo's sessions.** "Autonomous commit / push / CI is
    authorized … push to `master`". That's fine as disclosed, but a visitor's own AI tools may read it as
    instructions. A one-line header saying who it's for would help.
15. **The stale-data disclaimers are themselves a tell.** `PROJECT_STATE.md`: "Never quote these forward". The README
    says its numbers are "not updated by hand after every run". It's honest, but a reader can't tell which numbers are
    current.

## 4. Top 10 fixes, ranked

1. Triage the 110 upstream reports into "clear FP32 bug in Ruffle's golden", "host-dependent or trivial" and
   "image", then file a small first batch by hand, with captures attached and after asking Ruffle maintainers how
   they want to receive them.
2. Stop sending readers to "Live demos" for the "five demo games" speed claim: publish the evidence (raw rounds, the
   Ruffle build used, the shim patch) or move the claim out of the headline.
3. Rewrite the build table on the seedling-wasm landing page in plain language, and explain Archipelago-CC in one
   sentence in the main README.
4. Strip internal slice and decision codes (A1, B1, D12a, s28 w2-…) from the docs meant for people and the Ruffle
   attribution README, or replace each with a plain phrase.
5. Add `ruffle_matched` as a column to `RUFFLE_RESULTS_GRAPHICS.md`, so pass + rm + fail adds up on the page the
   README calls "the live numbers".
6. Copy the FP32 capture into each upstream report (or `flash_fixes/`), instead of citing a session path in the
   history repo.
7. Add a short note to `RUFFLE_COMPARISON.md` that Ruffle's figure counts `test.toml` flags, not a run, and that the
   corpus is this project's development target, not a held-out benchmark.
8. Make the Pages front page lead with the recompiler and Seedling, and move the frozen legacy catalogue below or
   into its own page.
9. Ship the `licenses/` folder from swfrecomp-browser in seedling-wasm, so the Ruffle MIT notice travels with the
   wasm.
10. Move the paths for one machine out of `GETTING_STARTED.md` into a contributor or agent doc, and start splitting
    `action.c`.

## 5. What was good

- **Honest headline.** "`ruffle_matched` is **not** a Flash pass", "is retracted", "not like for like: run with
  `AVM2_NO_INTRINSICS=1`". Few projects volunteer their own weak spots on the front page.
- **Ruffle attribution is real.** A 165-row per-function table, with Ruffle source paths and commits, and flags for
  code that was unattributed before the audit or is near-verbatim. Spot-checks against `~/CC/ruffle` all matched:
  - `clampToI32` ↔ `core/src/avm1/clamp.rs`;
  - `decimal_shift` ↔ `core/src/avm1/value.rs:596` (credited at `action.c:74066`);
  - `flash_format_double` ↔ `f64_to_string`.

  The MIT text is in `third_party/ruffle/`, and `THIRD_PARTY_NOTICES.md` is thorough.
- **The tone towards Ruffle is respectful.** "the Flash emulator that actually preserves Flash content today …
  leans on it heavily". Holding the reports back from automated filing was the right instinct.
- **The numbers reconcile.** README → results table → comparison table agree to the test. A pass is defined
  precisely, including handling of `[approximations]`.
- **GETTING_STARTED looks followable.** Exact commands, expected output, a sha256 for the Dawn tarball, and a dated
  fresh-clone check on bare Docker. No relative links were broken in the 12 main docs I checked.
- **The tooling is useful to Ruffle.** The FP32 oracle and `flash_fixes/`, with the original `.upstream` kept beside
  each fix, are a real contribution to knowing what Flash does.
- **The sibling repos say what they are on line 1** (swfrecomp-browser: "a release copy … the code and its issues live
  in SWFRecomp-CC"; history: "This is not git history"). All four Pages URLs returned 200.
