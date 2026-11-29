# First-impressions review: PeerInfinity/SWFRecomp-CC (from a Ruffle developer's chair)

Reviewed 2026-11-28 from blob-less clones of `SWFRecomp-CC` (HEAD `7540a7ad3`), `seedling-wasm`,
`swfrecomp-browser` and `SWFRecomp-CC-history`, plus a Ruffle checkout at `0ddd12b6a` for spot-checks. I built and
ran nothing. I fetched the live Pages URLs with curl; they all return 200, but I could not drive WebGPU from here,
so I have **not** seen any demo actually run.

## 1. Verdict

This is a serious, unusually well-documented project, and on attribution it treats Ruffle better than most
projects that borrow from it. The top-level README is clear, honest about what `ruffle_matched` means, and credits
Ruffle in tone and in law: an MIT notice, a 165-row per-function attribution table, and source comments that, in
every port I checked, name the right Ruffle file and match the Ruffle code line for line. The weak spots are
second-level. The headline test counts disagree with the project's own results files. The agent manual at the root
(`CLAUDE.md`) is stale and contradicts the README. Once you leave the README you hit dense internal shorthand
("s30", "rm", "TP", "D12a", "fan-out", "the maintainer's ruling"). And the older parts of `RUFFLE_VS_FLASH_DIFFERENCES.md`
say a Ruffle golden is wrong when it isn't, in at least one case I checked. Nothing I found has been reported
upstream to Ruffle, even though the README pitches the corrections as public "for Ruffle's developers". I'd come
away curious and broadly impressed, but I wouldn't cite the numbers or the "Ruffle is wrong" list until those are
tightened.

## 2. What I understood

**At 2 minutes** (README only): an ahead-of-time recompiler, SWF bytecode (AVM1 and AVM2) to C, plus a C runtime,
built natively or to WASM+WebGPU. It is a fork of LittleCube's SWFRecomp, and the idea comes from N64Recomp. It
targets Flash Player 32 behaviour and measures itself with Ruffle's test corpus: 96.7% byte-exact trace passes, and
564/701 image comparisons. It is mostly developed by Claude Code sessions. It is for Flash-preservation people and
for anyone who wants a specific game (Seedling) to run fast in a browser. I trusted the claims more than usual,
because the README volunteers its own caveat ("`ruffle_matched` is **not** a Flash pass. About 85 of those 131 rows
... are real gaps") and links real CI runs. Both runs exist and both passed (`gh run view 46170120039`,
`46111106971`).

**At 30 minutes:**

- **The architecture is real and distinctive.** Bytecode is translated per method into C. The timeline is compiled
  into a C function per frame. Shapes are tessellated at recompile time with libtess2. Two separate VMs and heaps.
  `ARCHITECTURE.md` §5 is a good, fair comparison table written *for* Ruffle developers, including the costs
  ("No dynamic content", "Two of everything").
- **The runtime is huge and monolithic.** `SWFModernRuntime/src/actionmodern/action.c` is **90,115 lines**.
  `avm2_display.c` is 22,737 lines.
- **A lot of it is Ruffle translated to C.** Whole files (`avm2_bytearray.c`, `avm2_json.c`, `avm2_dictionary.c`,
  events, regexp, XML, Vector), WGSL shaders from `render/wgpu/shaders/`, the verifier structure from
  `core/src/avm2/verify.rs`, and more. That's well disclosed (below).
- **The test methodology is better than I expected:** sharded CI on Ruffle's full corpus, a scripted FP32 oracle,
  and `flash_fixes/` with sha256-pinned overrides that report `STALE`/`UPSTREAMED`. Its rules
  (`flash_fixes/README.md`: "The evidence is a real Flash Player 32 capture ... never a Ruffle render and never our
  own output") are exactly right.
- **There are two layers of docs.** The polished visitor layer (README, GETTING_STARTED, ARCHITECTURE,
  THIRD_PARTY_NOTICES, the attribution README) reads well. The agent working layer (`CLAUDE.md`, `PROJECT_STATE.md`,
  `_investigation/*.md`, `NO_GO_REGISTER.md`) is written in session shorthand and is partly stale.
- **The sibling repos are deployment and provenance satellites,** not separate products. I didn't see that until I
  opened each one.

What I expected and didn't find: any issue or PR filed against `ruffle-rs/ruffle`. A grep of all `.md` files for
`github.com/ruffle-rs/ruffle/(issues|pull)/` finds nothing. Also missing: a "known limitations" section in the README
(no dynamic loading, Chromium only for the in-browser compile), and a plain statement of what share of *real-world*
SWFs work, as opposed to test-corpus rows.

## 3. Findings

### Blocking (would put a Ruffle developer off)

**B1. "Ruffle golden is wrong" claims that Ruffle's own files contradict.**
`ruffle-tests/tests/swfs/avm1/_investigation/RUFFLE_VS_FLASH_DIFFERENCES.md` opens: "Tests where the Ruffle
expected output appears to match Ruffle's own implementation rather than Flash Player's actual behavior."

Its `native_objects_swf6` entry says: "Ruffle's `native_objects_swf6` test expects `new TextField(): non-object:
undefined`, suggesting Ruffle's SWF6 implementation returns `undefined` ... **Decision:** Keep Flash-correct
behavior". Two problems with that:

- In Ruffle, `output.txt` is the Flash Player recording and `output.ruffle.txt` is Ruffle's own output for a
  `known_failure`. In this test **both** say `new TextField(): non-object: undefined` (line 56 of each). The Flash
  golden itself says `undefined`.
- The only evidence offered is the project's own passing `textfield_props_swf6` test, which breaks the project's
  rule ("never our own output"). No FP32 capture is cited, and the test has no `flash_fixes/` entry.

The `xml_attributes_read` entry (Flash enumerates in "reverse insertion order") also cites no capture, and
Ruffle's `test.fla` there suggests a Flash-authored golden. Entries in this pre-oracle style sit beside rigorous,
capture-backed entries with no visible marker that tells them apart. The README then presents the file as
evidence: "recorded ... with the evidence ... public, for anyone who wants to check them, Ruffle's developers
included". A Ruffle developer who checks one of the first entries and finds it wrong will discount the whole list,
including the good entries.

**B2. The corrections are offered to Ruffle but never delivered.** The README says the FP32-corrected goldens are
"public, for anyone who wants to check them, Ruffle's developers included". But there is no linked upstream issue or
PR anywhere. Meanwhile `flash_fixes/` holds 56 files of FP32-verified corrections to Ruffle goldens (with
`.upstream` originals and an `UPSTREAMED` detector), and `SWFRecompDocs/reference/ruffle-local-patches.patch` holds
local patches to Ruffle's exporter. To a Ruffle developer, a capture-backed golden fix is the single most valuable
thing this project could send. Right now we would have to come and find it.

**B3. The headline numbers don't match the project's own result tables.**

| Source | Graded | Pass | Commit |
|---|---:|---:|---|
| README "Headline results (2026-11-28)" | 4,927 | 4,763 | `d387fcee5` + `3dfab1277` |
| `ruffle-tests/results/RUFFLE_RESULTS_GRAPHICS.md` | 4,974 | 4,810 | `ab18c4dff1c6`, a newer commit |
| `SWFRecompDocs/plans/PROJECT_STATE.md` | 4,921 | 4,760 | |

The 47-row gap is exactly `from_shumway/avm1` (47/47), which the README and PROJECT_STATE leave out, even though
the README calls its figure "the full mirrored corpus". The README does say "These numbers go stale", but the
discrepancy is a missing suite, not staleness. The rates happen to agree (96.7%), so the claim stands; the counts
just need reconciling. Also, the 347-row `regression` suite (the project's own fixtures, 100%) is folded into the
same total as the Ruffle corpus. It should be reported separately.

### Confusing

**C1. `CLAUDE.md` is stale and contradicts the README.** The README invites visitors to read it ("it is also a
fair summary of how to work in this tree"). But it says "## Current Focus: Ruffle AVM1 Test Suite", "~720 AVM1
tests from Ruffle (100% filtered pass rate)", "~1220 AVM2 tests", and "641 tests from Ruffle project" (lines 56,
101–102, 114). The live table has 795 AVM1 tests at 97.7% and 1,354 AVM2 tests. Its line 148 also repeats the
"Ruffle test expectation reflects Ruffle's own behavior" framing from B1.

**C2. Internal shorthand that a visitor can't decode.** From `PROJECT_STATE.md` alone: "after fan-out session 30",
"s28's `trace-provenance`", "rm rows", "re-derive per row from TP before citing", "memory
`ci-baseline-must-be-read-fresh`", "the maintainer's ruling, 2026-11-24". From the attribution README: "decision D12a",
"the A1 audit". The latest commit messages read "repo cleanup S6 closeout — worktree + branch prune (291 local, 11
remote; p4h/wasm-leak held to P2)" and "S7: SWF allow rules ... (the maintainer's rulings)". None of these terms is defined
anywhere a visitor would land. (The first name in these phrases is presumably the maintainer's, but nothing says so.)

**C3. Sibling repos don't explain themselves from the main repo.** `seedling-wasm` starts with roles (`demo`,
`default`, `candidate`, `control`), "p4g ... R4 boss REPORTS", "tape v13 secondaries" and `__swfBridge`, plus a
dependency on a fourth repo (Archipelago-CC) that the main README never mentions. A newcomer wants one line: "play
`seedling_original`; the rest are bot/Archipelago test builds". That line is there, but it's buried under the
generated table. `SWFRecomp-CC-history` is clear, but nothing in the main README says it holds ~30 sessions of
AI-agent working notes, so "history" reads like git history. `swfrecomp-browser` is clear, but its root URL
`https://peerinfinity.github.io/swfrecomp-browser/` returns **404**; only `/recompiler/` works.

**C4. The live site and the README describe the in-browser recompiler differently.** README: "Download the C with a
build script, or compile and run it there with no toolchain installed". The live landing page
(`docs/index.html`): "download a build bundle ... that Emscripten turns into a WebGPU WASM page on your machine".
It omits the in-page compile. The README also leaves out what `swfrecomp-browser/README.md` says up front:
Chromium 137+ only (JSPI), cross-origin isolation, and a **110.7 MB** clang download for the compile step.

**C5. The Pages site calls itself "SWFRecomp", not SWFRecomp-CC.** It carries upstream-era marketing ("Preserving
Flash content forever", "near-native performance") and nothing on the page backs either claim. With an active
upstream SWFRecomp under the same name, it's unclear whose site this is.

**C6. Cross-suite docs live inside one suite's directory.** The documents that decide what counts as a pass
(`ACCEPTED_DIFFS.md`, `RUFFLE_VS_FLASH_DIFFERENCES.md`, `RUFFLE_COMPAT_TWEAKS.md`, `FLASH_BUGS_REPLICATED.md`) sit
under `ruffle-tests/tests/swfs/avm1/_investigation/`, inside a tree the docs describe as downloaded and untracked
(the `_investigation` directories are in fact tracked). `RUFFLE_VS_FLASH_DIFFERENCES.md` is 1,698 lines and 124 KB
in one file.

**C7. "Ruffle comparison" is a stale, partial snapshot.** `ruffle-tests/results/RUFFLE_COMPARISON.md` is a
2026-05-09 hand-run snapshot covering 1,122 AVM1-family tests (no AVM2). The results README says so, but nothing
in the README points to a current, honest "where are we vs Ruffle" view, and that is the first thing a Ruffle
developer will look for.

**C8. Game-specific code in the runtime.** ARCHITECTURE §5: "Fingerprint-gated native replacements for a few hot
library classes (Flixel)" (`avm2_flixel.c`). This is disclosed, which is good, but it matters for any performance
comparison with Ruffle, and the README's "speed in the browser" pitch doesn't mention it.

### Polish

- **P1.** `docs/demo.html:443,705` loads `https://unpkg.com/@ruffle-rs/ruffle` unpinned, so the side-by-side
  "Ruffle view" changes under the page with every Ruffle release, and its results can't be reproduced. Pin a
  version, and label the panel "Ruffle (nightly X)".
- **P2.** Tracked working files that look like clutter: `tools/divergence/perf/coerce_class_memo_ab_2026-07-14.log`,
  `tools/browser-test/baseline-probes/dj_seed_from_url.patch`, `tools/divergence/perf/ruffle-perf-shim.patch`.
  `.gitignore` is 332 lines and 13 KB, a sign of a lot of local debris. 9,379 tracked files.
- **P3.** `SWFRecompDocs/{deprecated,prompts,status}/` survive in the main repo as directories that hold only a
  README pointing to the history repo. That's fine, but it adds clutter to the tree.
- **P4.** `docs2/` ("a local-only demo site for SWFs that are not freely licensed ... never deployed") is a
  maintainer-local tool and needn't be in a public tree.
- **P5.** GETTING_STARTED's "Last fresh-clone check" was done "by three Claude Code cloud sessions". That's honest,
  but a single human-run check would carry more weight with a skeptical reader.
- **P6.** The repo has 7,305 commits, and many messages are session shorthand ("S6 closeout", "D12c fixes"). That's
  fine for the maintainer, but opaque in `git log`/blame.

### Spot-checks that held up (against `~/CC/ruffle` at `0ddd12b6a`)

- **`flash_format_double`** (`action.c`) against Ruffle's `core/src/avm1/value.rs:627` `f64_to_string`: a faithful
  transliteration (same subnormal `NORMAL_SCALE`, same structure), with the header comment "Port of Ruffle's
  `f64_to_string` (core/src/avm1/value.rs:627-809)". The cited line numbers match this checkout exactly.
- **`pass_scales[15]`** (`libswf/tag.c:3821,5473`) matches `swf/src/types/blur_filter.rs` `PASS_SCALES`
  byte for byte, with a comment "ported from Ruffle". The table flags it honestly: "unattributed before A1;
  near-verbatim".
- **Perlin turbulence** (`action.c:14692`) credits both W3C and Ruffle's `turbulence.rs` and carries the W3C
  copyright notice from Ruffle's file.
- **`avm2_bytearray.c` and `avm2_json.c`** both open with "port of Ruffle core/src/avm2/...".
- **The attribution audit's base commit `0ddd12b6a`** is a real Ruffle commit; it is this checkout's HEAD. The
  upstream-fix claim "Upstream Ruffle removed the trace in `71864d539`" checks out: `avm1: Remove "Target not
  found" trace`.
- **Runtime grep:** Ruffle avm2 test names appear in the runtime only in comments explaining why a behaviour
  matters, not as string-matched special cases (`netconnection_send_remote`, `abstract_classes`). I found no
  test-name gating.

## 4. Top 10 fixes, ranked

1. Audit `RUFFLE_VS_FLASH_DIFFERENCES.md`: mark every entry as "FP32-capture-backed" or "unverified", and fix or
   remove `native_objects_swf6`, whose Flash golden already says `undefined`.
2. Send the `flash_fixes/` corrections that are backed by FP32 captures upstream to `ruffle-rs/ruffle` as issues
   or PRs, and link them from each entry.
3. Make the README headline totals match `RUFFLE_RESULTS_GRAPHICS.md` (include `from_shumway/avm1`, or say it is
   excluded), and report the project's own `regression` suite separately from Ruffle's corpus.
4. Update `CLAUDE.md` or stop pointing visitors to it: its "641 tests", "~720 AVM1 (100%)" and "Current Focus:
   AVM1" contradict the README.
5. Add a glossary, linked from the README, for the internal shorthand (fan-out, sN, rm, TP, A1, D12x, S1–S7,
   ladder session, the people whose "rulings" are cited).
6. Add a short "Known limitations" section to the README: no run-time loading of unrecompiled SWFs, Chromium
   137+ with JSPI for the in-browser compile, the 110 MB clang download, WebGPU required, and Flixel-specific
   fast paths.
7. Refresh the Pages landing page: name it SWFRecomp-CC, drop the unsupported "near-native" and "forever" lines,
   and describe the in-page compile the same way the README does.
8. Publish a current SWFRecomp-vs-Ruffle comparison covering AVM2, generated by CI, to replace the May 2026
   AVM1-only snapshot.
9. Give each sibling repo a one-line "what this is to SWFRecomp-CC" opener (for seedling-wasm: "play
   `seedling_original`; the rest are bot test builds for Archipelago-CC"), and add an index page or redirect at the
   `swfrecomp-browser` Pages root, which currently returns 404.
10. Pin the Ruffle version in `docs/demo.html`, and move the cross-suite policy docs out of
    `tests/swfs/avm1/_investigation/` to somewhere like `ruffle-tests/policy/`.

## 5. What was good

- **Attribution is exemplary.** There's a per-function table with kind, Ruffle path, commit and honest flags
  ("unattributed before A1", "near-verbatim"); licence files for Ruffle, h263-rs and rust-flash-lso; and in-source
  comments that were accurate wherever I checked. Most projects that port this much from Ruffle do far less.
- **The tone toward Ruffle is respectful throughout.** "The Flash emulator that actually preserves Flash content
  today, and this project leans on it heavily."
- **The README is honest.** It discloses `ruffle_matched` openly, links real CI run IDs, and gives the image-test
  numbers separately rather than blending them in.
- **`flash_fixes/` is well engineered.** Its rules are right, its overrides are hash-pinned, and it reports
  `STALE`/`UPSTREAMED`. It is the right way to disagree with a golden.
- **`ARCHITECTURE.md` §5** is a fair design comparison that names its own costs.
- **`GETTING_STARTED.md` is concrete:** exact apt lines, expected output, timings, a sha256 for the Dawn tarball,
  and a recorded fresh-clone check. Every link I checked in it and in the README resolved.
