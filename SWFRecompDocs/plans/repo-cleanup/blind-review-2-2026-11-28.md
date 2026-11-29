# First-impressions review: PeerInfinity/SWFRecomp-CC

Reviewed at commit `644c4861f07afb0068882a853912dc52dc6ba4ed` (master, 2026-11-28). The reviewer played a Ruffle
developer with about 30 minutes to spend. Sibling repos were read at their landing pages: `seedling-wasm` @ `e9d8769`,
`swfrecomp-browser` @ `22639e8`, `SWFRecomp-CC-history` @ `7957e24`. Nothing was built or run. Ruffle source was
checked in a local checkout at `0ddd12b6a`.

## 1. Verdict

This is a serious, unusually honest project, and it treats Ruffle better than most projects that build on it. The
README is clear and well organised. Every headline number is traced to a CI run (both runs exist and succeeded). The
`ruffle_matched` status is labelled "not a Flash pass" wherever it appears. Ruffle-derived code is used under MIT,
with a 165-row attribution table, and the three ports I compared with Ruffle's source were faithful and credited. The
project has also produced 110 ready-to-file reports of Ruffle goldens that Flash Player 32 disproves. That is a real
gift to Ruffle, but none has been filed. The weaknesses are on the next layer down. The README's speed pitch is
contradicted by the project's own performance doc, which says it reached "Ruffle parity", not better. A few
statements ("byte-exact", "expected Flash output", which mode is the default) are looser than the code. Once you go
past README / GETTING_STARTED / ARCHITECTURE, the docs turn into AI-session working notes: references to agent
memories you can't see, session numbers, a 90,000-line `action.c`, and "moved to" stubs that the entry docs still
link to. A Ruffle developer would come away respecting the project, but wary of how far the test-suite numbers say
anything beyond this corpus.

## 2. What I understood

**At 2 minutes.** An ahead-of-time compiler turns SWF bytecode (AVM1 and AVM2) into C and builds it with a C runtime,
for native or WebAssembly/WebGPU. Ruffle's test corpus is the scoreboard, and a scripted Flash Player 32 projector
settles disputes. It claims 96.4% byte-exact on 4,580 Ruffle tests. It is not a general player: every SWF, including
loaded children, has to be recompiled in advance. It is developed almost entirely by Claude Code sessions under one
maintainer. Did I trust the headline? Mostly, because the caveats sit next to it (`ruffle_matched` is not a pass,
~85 of those rows are real gaps, the numbers go stale). That is rare.

**At 30 minutes.** The pass numbers are real CI output from a 5,400-line harness (`ruffle-tests/verify_output.py`).
"Pass" means the trace matches exactly, after stripping runtime boilerplate lines and leading/trailing blank lines,
and with Ruffle's `[approximations]` epsilons honoured. The score is against Ruffle's goldens with 100 entries
swapped for FP32 captures (`flash_fixes/fixes.json`), about 38 of them trace/config. The gnash suites are the weak
spot: `from_gnash/actionscript.all` is 193/243 strict pass (79.4%), and the effective number is propped up by 47
`ruffle_matched` rows. The architecture doc is a good comparison with Ruffle, and accurate where I checked it (lazy
AVM2 verification, lyon tessellation, gc-arena, pluggable renderers). The performance story is more modest than the
README suggests. The sibling repos are a release copy of the browser recompiler, a host for prebuilt Seedling builds
serving a third project (Archipelago-CC), and an archive of agent notes.

## 3. Findings

### Blocking (would put a Ruffle developer off)

**B1. The speed claim in the README is contradicted by the project's own analysis.**
- `README.md`, "The goal": *"The second purpose is speed in the browser. Recompiled AVM2 games run without
  interpreter dispatch, which is what makes games such as Seedling playable in a browser tab."*
- `SWFRecompDocs/reference/performance-optimizations-vs-ruffle.md:33,44-48`: *"Almost nothing in our catalog is an
  idea Ruffle lacks"*, *"the Seedling IC arc is recorded as landing at "Ruffle parity" (~47 ms), and the retracted 11x
  gap … resolved to 1.30x. Those levers were catching up to Ruffle's baseline, not passing it."*
- The README implies a tab can't play Seedling without this project, and the project's own data says otherwise. A
  Ruffle developer will read this sentence first and the retraction never. (The doc's claim about Ruffle's
  `type_aware_optimize` is correct: `core/src/avm2/optimizer/type_aware.rs:609`.)

**B2. 110 upstream reports exist, and none has been filed.**
- `ruffle-tests/upstream-reports/README.md`: *"110 reports … **Nothing has been filed upstream** (repo-cleanup ruling
  D13b)"*. The README says it twice.
- The reports are good. `avm1/goto_rewind_movieclip_replace` checks out against Ruffle's tree: Ruffle's
  `output.txt` has the extra `Child A frame 1` line, the test is `known_failure`, and FP32 reportedly agrees with
  `output.ruffle.txt`. Keeping that unfiled while advertising "Ruffle passes 4,139 (90.3%)" next to "we pass 4,420"
  (`RUFFLE_COMPARISON.md`) reads as scoring points instead of helping. File a handful, or say why not.

**B3. Docs cite agent memories and session archives that a reader can't open.**
- 55 `memory \`…\`` citations across docs, for example `PROJECT_STATE.md`: *"Never quote these forward: re-read the
  newest results (memory `ci-baseline-must-be-read-fresh`)"*. Wiki-links in `performance-optimizations-vs-ruffle.md`
  such as `[[rwk-ruffle-gap-is-1_3x-not-11x]]` don't resolve anywhere.
- `GLOSSARY.md` admits it: *"A note in the agent's persistent memory (outside the repo) … A reader without that
  memory can skip these."* Some of these memories are cited as the reason for key conclusions, such as the 11x→1.3x
  retraction. Evidence a reader can't check is not evidence.

### Confusing

**C1. "Byte-exact" overstates what the harness checks.** `README.md`: *"Pass (byte-exact trace output)"*;
`GLOSSARY.md`: *"matches the golden byte for byte"*. `verify_output.py` honours `test.toml` `[approximations]`
epsilons and number patterns (`_lines_approx_equal`, l.1378; 49 Ruffle tests use approximations), drops lines that
match `BOILERPLATE_PATTERNS` (l.1174, including `^\[Frame \d+\]`, which a real trace could print), and trims blank
edge lines. That is the same rule Ruffle uses, so it's fine. Say "exact, with Ruffle's approximations".

**C2. Which mode is the default contradicts itself.** `GLOSSARY.md`: *"**graphics** (the default) runs the real
player loop"*. `GETTING_STARTED.md` §5: *"These runs use the default **no-graphics** build"*.
`verify_output.py:4495`: *"Default 'no-graphics'"*. (The glossary means the CI default. Say so.)

**C3. The entry docs point at stub files.** `GETTING_STARTED.md` §7 and `ruffle-tests/README.md` "Statuses" send you
to `ruffle-tests/tests/swfs/avm1/_investigation/RUFFLE_VS_FLASH_DIFFERENCES.md` etc. That file is now a one-liner:
*"Moved to `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (repo cleanup slice B1, 2026-11-28)."* The README
links the new path. Two doc generations live side by side.

**C4. "Going further" leads into an agent onboarding chain built on superseded pages.** `GETTING_STARTED.md` links
`SESSION_START_GUIDE.md`, whose step 1 is *"Read `…/_investigation/OVERVIEW.md`"*. That page opens with
*"SUPERSEDED (2026-11-28): every number on this page is stale."* Then comes `SESSION_NOTES.md`. A human who follows
"going further" ends up reading 2026-07 status logs.

**C5. The headline numbers already disagree with the table they cite.** README: 4,416 / 4,580, 131 rm, 33 failing
"as published at commit `a86c97c1c`". `RUFFLE_RESULTS_GRAPHICS.md` at this snapshot (commit `0ffde6a2e287`): 4,420 /
4,584, and `RUFFLE_COMPARISON.md`: 130 rm, 34 failing. The README does warn that numbers go stale. Still, a visitor
who clicks through sees a mismatch within seconds. Generate the README block from the table, or drop the exact
figures.

**C6. The Ruffle comparison is easy to misread.** `RUFFLE_COMPARISON.md`: *"We pass 4,420 of 4,584 (96.4%). Ruffle
passes 4,139 (90.3%) by its own `test.toml` flags."* Ruffle's 90.3% is a count of flags, not a run. Ours is scored
against goldens that this project partly rewrote (`flash_fixes`), on a corpus that is also the development target.
The fine print explains part of this, but the bold line invites a "we beat Ruffle" reading. Also say how many of the
283 "we pass, Ruffle KF" rows pass only because their golden was swapped.

**C7. The image claim on the gallery page.** `docs/index.html` (live): *"Every frame we render on CI, graded
pixel-by-pixel against the expected Flash output"*. The project's own glossary says *"some [goldens] are Ruffle's own
output"*, and for PNGs that share is not small. Say "against Ruffle's reference images".

**C8. Jargon at every layer below the README.** Session/plan shorthand appears in code comments, such as `action.c`:
*"Model (session 21, w2-arraysort-m3)"*, `gradient_ramp.h`: *"separate legs with their own blast radius"*, in docs
(*"the maintainer's ruling"*, *"D13b"*, *"s28 TP"*, *"Arc §31"*, *"ladder"*, *"rung"*) and on the seedling-wasm landing page
(*"R4 boss REPORTS"*, *"tape v13 secondaries"*, *"L57/L112"*, *"pin-policy.md is the law"*). The GLOSSARY decodes
most of it, which helps, but a human reader shouldn't need it to read a code comment.

**C9. Agent voice leaks into reference docs.** `performance-optimizations-vs-ruffle.md:50-53`: *"The prompt warned
that the tempting error is filing something as impossible … and I have filed it as B"*. "The prompt" and "I" are a
worker session's voice. It reads as a pasted transcript, not a reference.

**C10. seedling-wasm's purpose is buried.** The landing page is mostly about Archipelago-CC builds (bot, control
arms, pin policy), and its table is *"GENERATED … by scripts/procgen/seedling-wasm-readme.mjs"* in *another* repo.
The one line a visitor needs ("▶ PLAY SEEDLING — the original game") is good. Everything after it is for a different
audience.

### Polish

- **P1.** `README.md`, "How this project is developed": a double parenthetical, *"(fan-out reports, session briefs,
  dated status logs) (about 30 sessions of AI-agent working notes)"*.
- **P2.** The GitHub repo has no description and no topics (`gh api` returns `description: null, topics: []`). The
  landing card is blank.
- **P3.** Monolithic source: `SWFModernRuntime/src/actionmodern/action.c` is **90,119 lines**,
  `avm2_display.c` 22,737, `tag.c` 17,662. That is hard for anyone, human or diff viewer, to review.
- **P4.** Vendored duplicates: zlib and lzma are each vendored twice (`SWFRecomp/lib/` and `SWFModernRuntime/lib/`).
  SDL3 is 2,126 files and used only for native windowing. About 4,000 of the 9,565 tracked files are third-party.
- **P5.** 266 tracked `_investigation/*.md` files sit inside the test-corpus tree (`ruffle-tests/tests/swfs/*/`),
  mixed in with downloaded upstream tests, plus `_rando`, `_swfbridge`, `_eq_tas` and `_rwk_tas` directories with no
  explanation at the top level.
- **P6.** `.claude/pipeline-handoff.md` (20 KB) and `CLAUDE.md` (13.5 KB, *"Autonomous commit / push / CI is
  authorized"*) at the root. The README explains them, which is the right call, but they are still the biggest files a
  visitor sees at the root.
- **P7.** `RUFFLE_COMPAT_TWEAKS.md` describes itself as *"arbitrary adjustments … we chose the value that makes the
  Ruffle test pass"*, then its first entry's B1 follow-up says it is actually Flash behaviour. Either re-file the
  entry or retitle the doc.
- **P8.** The prebuilt Dawn comes from yet another repo (`PeerInfinity/dawn-prebuilt`) that no README lists. It is
  hash-pinned, which is good, but name it under Relationships.
- **P9.** Ruffle attribution was added late. The attribution table flags 5 rows *"unattributed before A1"* (audit
  dated the review day). It is fixed now, and saying so openly is to the project's credit, but some readers will
  notice.

### Live demos

I could reach all four pages over HTTP (200): the gallery, `/recompiler/` (both copies), and Seedling. The gallery's
text and links load and match the README. It loads Ruffle from `unpkg.com/@ruffle-rs/ruffle` for the side-by-side
view, which is the proper way to embed it. I could not *run* any of them: this environment has no WebGPU browser,
and the pages need WebGPU, and Chromium 137+ for the in-page compile.

### Ruffle-port spot checks (against `~/CC/ruffle` @ `0ddd12b6a`)

| Port | Ruffle source | Result |
|---|---|---|
| `SWFModernRuntime/src/libswf/shape_hit_test.c:121` `winding_number_curve` | `render/src/shape_utils.rs:1020` + `solve_quadratic:1139` | Faithful. Same quick-reject, coefficients and root ordering, epsilon 1e-7 equal to `COEFFICIENT_EPSILON`. Credited. Both versions have identical `b>=0` / `b<0` branches, so the "Citardauq" comment is inherited from Ruffle as is. |
| `action.c` ~l.75962 AVM1 `Array.sort` quicksort | `core/src/avm1/globals/array.rs:761` `qsort` | Same leftmost-pivot partition, credited with its path. It deliberately differs from Ruffle (snapshot plus write back only the moved slots) and cites gnash evidence. A Ruffle developer might want that as a bug report. |
| `include/gradient_ramp.h` | `render/wgpu/src/mesh.rs:256` `CommonGradient::new` | Faithful description of Ruffle's cursor and duplicate-ratio rules, credited. |

The licence is handled correctly. `third_party/ruffle/LICENSE-MIT.txt` reproduces Ruffle's notice (*"Copyright (c)
2018-2022 Ruffle LLC … and Ruffle contributors"*), chooses MIT from MIT-OR-Apache explicitly, and gives h263-rs and
rust-flash-lso their own files. I did not find test-name or SWF-hash special cases in the runtime. The only
fingerprint gate is the disclosed Flixel one.

## 4. Top 10 fixes, ranked

1. Rewrite the README's "speed in the browser" bullet to match `performance-optimizations-vs-ruffle.md`, which found Ruffle parity on Seedling and not a speed-up.
2. File the strongest FP32-disproved-golden reports at ruffle-rs/ruffle, or state plainly why they are being held, before publishing comparisons against Ruffle's pass rate.
3. Remove or inline every `memory \`…\`` and `[[…]]` citation in tracked docs, so that every conclusion rests on evidence a reader can open.
4. Generate the README's headline block from `RUFFLE_RESULTS_GRAPHICS.md` in CI (or quote only rounded figures), so it never disagrees with the table it cites.
5. Replace "byte-exact" / "byte for byte" with "exact, with Ruffle's `[approximations]` rules and boilerplate lines removed", in the README and GLOSSARY.
6. In `RUFFLE_COMPARISON.md`, label Ruffle's 90.3% as "by known_failure flags", and give how many "we pass, Ruffle KF" rows depend on a swapped golden.
7. Point `GETTING_STARTED.md` §7 and `ruffle-tests/README.md` at `ruffle-tests/policy/`, and drop the `SESSION_START_GUIDE.md` link from "Going further" (or rewrite that guide so it doesn't start at a superseded page).
8. Fix the graphics/no-graphics "default" contradiction in `GLOSSARY.md`, and the "expected Flash output" wording on the gallery page.
9. Strip session/worker shorthand (`session 21, w2-…`, "blast radius", "the prompt warned … I have filed") from code comments and reference docs, keeping the history-repo link where provenance matters.
10. Add a GitHub description and topics, and split `action.c` (90k lines) along its existing sections, so the code can be reviewed.

## 5. What was good

- The README is a model of honest framing: known limitations up front, `ruffle_matched` caveated every time, the
  Flixel fast path disclosed with an off switch (`AVM2_NO_INTRINSICS=1`), and "not a general Flash player" stated
  plainly.
- The attribution to Ruffle is thorough and correct: a per-function table, MIT chosen explicitly, Ruffle's copyright
  line reproduced, and the late-attributed rows flagged rather than hidden. The ports I checked were faithful.
- The FP32 oracle and `upstream-reports/` are useful to Ruffle as they stand: each report includes the diff, capture
  method and reproduction steps.
- GETTING_STARTED is concrete: pinned commands, expected output, timings, a sha256 for the Dawn tarball, and a dated
  fresh-clone verification table.
- `ARCHITECTURE.md` §5 is a fair, accurate one-table comparison with Ruffle, including the costs of the design
  ("two of everything", no dynamic content).
- Moving the agent-session notes to a separate history repo was the right call, and its README says exactly what it
  is: *"Nothing here is needed to build, run or test SWFRecomp-CC."*
- All README links resolve, and the cited CI runs exist and are green.
