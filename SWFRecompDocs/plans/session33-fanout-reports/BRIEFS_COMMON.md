# Session 33: corpus fan-out (dual-axis #25), pictures and speed, common brief. ALL WORKERS READ THIS FIRST.

**Session mode: CLOUD-FIRST (user directive 2026-10-16, standing).** Every step that can run in the cloud
does, so the maintainer's machine stays idle. All wave-1 diagnosis slots and wave-2 implementation
slots are Claude Code **cloud sessions** in the "SWFRecomp fan-out" environment. The coordinator
stays local only to merge, dispatch CI, and run the few things that exist only locally (the Ruffle
exporter oracle, our local Ruffle exporter edits, real-GPU browser timings). Everyone runs
on **Opus**. Procedure of record: `SWFRecompDocs/plans/graphics-fanout-playbook.md` §5a.

Be efficient: no full suites, no idle polling, no re-diagnosing what a prior report already proved.
The weekly and 5-hour Opus limits are the real risk this session.

## Your box

You have the box to yourself: Ubuntu 24.04, 4 CPU, 15 GB RAM, root. The environment's setup script
already installed the apt deps, Pillow and the prebuilt Dawn (`/root/CC/dawn-install`, symlinked as
`/home/user/dawn-install` so `verify_output.py`'s default resolves). Check `cat $HOME/CC/SETUP_STATUS`
first; if Dawn or apt says FAILED, say so in your report and do no-graphics work only. **Never
download Dawn or other binaries yourself**: the setup script is the sanctioned path.

Graphics mode in the cloud runs Dawn on mesa **lavapipe**, the same rasterizer family CI grades on.
Local Dawn renders on the coordinator's box are NOT CI-identical; yours may be. Before you trust an
absolute verdict against a golden PNG, prove fidelity on one row: your *before* render must be
byte-identical to CI's actual PNG for that row (`git fetch origin ruffle-image-results`; the branch
holds the failing actual PNGs from the last images run). If it is, local grading is CI-grade for
that row. Otherwise only A/B (before vs after, md5) is valid.

## Setup (every worker, in this order)

**Two repos.** Code, fixtures and state docs are in SWFRecomp-CC (your clone). Briefs, prior reports, ledgers and
oracle captures are in the public history repo. ⛔ Do not call add_repo. Read it with
`git clone --depth 1 https://github.com/PeerInfinity/SWFRecomp-CC-history /root/history` (read-only; never push there).
`SWFRecomp-CC-history:<path>` = `/root/history/<path>`; a bare `sessionNN-fanout-reports/<x>` below means
`/root/history/SWFRecompDocs/plans/sessionNN-fanout-reports/<x>`.

```bash
cd <repo root>                                 # the cloud clone of PeerInfinity/SWFRecomp-CC
git fetch origin && git checkout -B fanout/<your-slug> origin/master
cat $HOME/CC/SETUP_STATUS
(cd SWFRecomp && mkdir -p build && cd build && cmake .. >/dev/null && cmake --build . -j4)
ruffle-tests/download_tests.sh <only the categories you need>   # NEVER --clean
export SWFRECOMP_COMPILE_TIMEOUT=2400
```

Only the `regression` suite is in git; everything else comes from `download_tests.sh` (upstream
Ruffle master at the time you run it; note the upstream SHA it reports in your report).

**Ruffle source**: there is no Ruffle checkout in the cloud. Clone it yourself:
`git clone --filter=blob:none https://github.com/ruffle-rs/ruffle /root/ruffle` (blobless keeps history, so
`git -C /root/ruffle log -p -- <path>` works). The coordinator's checkout and the last CI runs are at `3e5914c74`. The upstream
commit that added a test usually states the Flash rule it pins: read it before you fit one.
Read source with `grep`/`sed`; do not build Ruffle (it takes far too long on 4 CPUs).

**No Ruffle exporter oracle in the cloud.** If your diagnosis needs a fresh Ruffle exporter run, write the exact
request in a `## LOCAL ORACLE REQUESTS` section of your report (SWF path, frames, what you need from it). The
coordinator runs it locally and archives the output for the wave-2 worker. Do not block on it: finish everything else.
Exporter limits (measured s25): it **never fires `setTimeout`/`setInterval` callbacks**; it renders at **HIGH quality
only**; it rejects a zero/negative-width header RECT. It is a FALLBACK oracle now (below).

## A REAL FLASH ORACLE EXISTS (coordinator-run; first-choice oracle since s27)

The coordinator runs **real Flash Player 32** (debug projectors, Linux LNX 32,0,0,465 and Windows) locally via
`tools/flash-oracle/` (read its `README.md`: it is in the repo). The binaries never leave the coordinator's box, so you
cannot run it in the cloud.
- `run_trace.py`: traces. **AVM1 runs in DIRECT mode, pinned 1:1** (the default; a root stub loads the test into
  `_level0` once the window settles). `--wrapped` (AS3 wrapper, exact `num_frames` cut) changes `_root` and depths: it
  produced false "Flash refutes" verdicts in s27, so never use it for AVM1 `_root`/depth questions. XTest **typing** via
  `--type`; no mouse input.
- `run_image.py`: stage PNG via an AS3 `draw()` wrapper; **`--screen`** grabs the real screen, and is REQUIRED for
  non-LAYER blend modes (`draw()` mis-renders them). Direct runs are window-pinned (unpinned runs < 640 px wide were
  scaled). Flash renders at its default HIGH quality unless the SWF sets quality itself.
- **Flash is the first-choice oracle**: the exporter/runner are Ruffle, fallbacks only. Put Flash needs under
  `## LOCAL ORACLE REQUESTS` as "FLASH: <fixture dir or corpus test>, trace|image, frames, direct|screen, what to
  compare". Ship a built SWF (or a build script the coordinator can run locally) with every request. The coordinator
  runs them between waves and archives the outputs under `session33-fanout-reports/wave-1-captures/`; wave-2 briefs
  name the archived goldens you must use. **A Flash golden overrules a Ruffle golden and any analytic derivation.**
- Traps measured so far: a synthetic square-glyph DefineFont2 fixture can be **Flash-invalid** (Flash drew no glyphs
  when the font's code table was not ascending), so a fixture with a font must be checked in Flash before its golden
  counts; the exporter's text-field border corners differ from Flash by 64 on the 4 corner pixels per box; FP9 ≠ FP10+
  (s27 booked gnash `test12` "Flash-ward" because we matched `output.fp9.txt`; FP32 prints `output.fp10.txt`). **Grade
  against FP32, never against an FP-version variant.**
- s29/s30 traps: a commit that sweeps binaries through `git merge-file` empties them (coordinator-side); FP32 AVM2
  `for…in` order is hash-scattered AND differs between runs (never fit a model to one capture); FP32 timers in
  tie/catch-up cases need several captures + a bound check.
- **Flash render models: `graphics-fanout-playbook.md` §31 (s32) and §30 (s31), main repo. Read both before any pixel work.** In short:
  LOW shapes are rasterised from their paths: every point rounds to a whole px (ties to even), row r is sampled at y = r, a span covers round(x_left) to round(x_right) - 1,
  a curve is stepped down the rows by its slope. HIGH fills and strokes are the same scan on a grid 4 times finer in x and y; the colours of the 16 sub-pixels are averaged and cut to a whole level (`hqs_*`, `HIGH_SCAN` in `stroke_snap.h`, graded builds only).
  A gradient is one of 256 ramp entries per pixel, read at the pixel's top-left corner, at every quality. One bitmap sampler with mip levels. Display filters work in whole levels. Turned (3D) objects are drawn into a flat bitmap, then stretched.
  Older statements (s29: "exact x on 4 sub-scanlines", the s29 LOW stroke raster) are WRONG models: do not use them.
  **A new way to draw must call `filter_ext_note_draw`, or a filter cuts it away.** Kill switches: `SWF_HIGH_SCAN=0/1/2`, `SWF_BITMAP_MIP=0`, `SWF_FILTER_BOUNDS=0`.
- **Captures you can use at once:** `session32-fanout-reports/wave-1-captures/README.md` and `session32-fanout-reports/pre-launch-oracles/README.md` list every s32 capture and what it shows;
  `session33-fanout-reports/pre-launch-oracles/README.md` lists the ones of this session (it may be filled after you start: `git -C /root/history pull` before you ask for a capture).
- **The oracle replays a mouse** (`run_trace.py --mouse`, Linux, plays `input.json` after a given log line). No keys except typed text. `run_image.py` does not bring child movies along; `direct_shot.py` does.
- **s31/s32 traps:** a golden can be Flash and still be the wrong quality (a LOW recording graded at HIGH): ask for both qualities before you fit a rule.
  Two rules fitted to ONE capture were refuted by the next one: hold a capture or a corpus row out of the fit. `gcc -E` with a missing include path
  prints an almost empty file: read its stderr before you trust "the preprocessed output is identical".
- s28 traps: any pinned AVM1 quality=low capture from before 2026-11-25 was really HIGH (old stub); Flash TIMERS are
  wall-clock nondeterministic in tie/catch-up cases, so ask for several captures and grade with a bound check; ask for
  `--log-warnings` where the golden has `Warning:` lines. Max 4 parallel Linux captures, so keep requests tight.

## Flash fixes (`ruffle-tests/flash_fixes/`, 188 entries)

The maintainer (2026-11-24): match Flash, not Ruffle; document every Ruffle≠Flash difference; store fixes for bad Ruffle goldens
and re-apply them after every download. `download_tests.sh` runs `apply_flash_fixes.py` at its end, so a fixed golden is
what you and CI grade against (the original is kept as `<file>.upstream`). Read `ruffle-tests/flash_fixes/README.md`.
- If your work proves a corpus golden ≠ FP32 (a coordinator-run capture), say so in your report as a **flash_fixes
  candidate**, with the capture. The coordinator adds entries; workers do not edit `fixes.json` unless the brief says so.
- Every Ruffle≠Flash difference you confirm gets an RvF entry
  (`ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`), append-only at EOF. It must cite an FP32 capture; without one
  mark the claim "unverified".
- s28's `trace-provenance` checked every failing and `ruffle_matched` TRACE golden against FP32
  (`session28-fanout-reports/trace-provenance.md`, plus its `trace-provenance/` captures). Read the rows for your family
  before asking for a new capture: many FP32 outputs already exist on master.

## Baseline — read fresh (verify before implementing anything)

- **Code baseline: SWFRecomp-CC `origin/master` as you fetch it** (the last graded code is `d69e2afb5`; later commits are docs and results). Your *before* leg is always `origin/master`.
- **Graphics run of record `51735087421`** (results `533cd79d3`, pictures included): trace 5,397 rows, 5,237 pass, 86 `ruffle_matched`, 74 failing; pictures 711 pass, 71 fail.
  No-graphics `51735102746` (results `9b505799c`): 5,235 / 86 / 76; it differs only by `audio/aac` and `avm2/audio_computespectrum`. **Never quote a total from a brief; read it.**
  Of the 160 rows that do not pass, 133 are per-version variants (`__fpN`: they record an older player, and the runtime has no version knob: NOT work). The bare rows are in `s33-baseline-bare-rows.txt`,
  the failing pictures with their outliers and limits in `s33-baseline-pixel-failing.txt` (both in the session dir).
- `from_shumway/as3-loader/bug1157243/empty` is a known load flake.
- **`ruffle_matched` is NOT a pass**: most rm rows have Flash goldens and are real gaps.
- **State docs:** `SWFRecompDocs/plans/PROJECT_STATE.md`, `NO_GO_REGISTER.md` (every standing NO-GO with its reopen criterion), trace board
  `polish-sweep-arc.md` §33 (what is left: §33.4), pixel board `graphics-fanout-playbook.md` §31. Read the prior report for your family in
  `/root/history/SWFRecompDocs/plans/session32-fanout-reports/` (and s31, s30, s29, s28), and grep the arc and playbook for a verdict on it.
- Every per-version row `<test>__<variant>` is graded: include the variant rows of any gnash test in your 0-loss gate.
- **Yield expectations.** The cheap wins are gone. A priced NO-GO with its completion mechanism is a full deliverable;
  do not stretch a lead to look like a flip, and do not pad a report. A Flash-correct change that loses a Ruffle-golden
  row is a priced loss to disposition (RvF), never a reason to keep the Ruffle behaviour. **Price every loss by name.**
- **Oracles.** Rows whose golden is a real Flash reference (the `flash_fixes` entries, the Flash-provenance goldens
  in `session27-fanout-reports/golden-provenance.md` and `session28-fanout-reports/trace-provenance.md`) are the only
  real Flash oracles for their paths: never regress them for a Ruffle match.
- **The N procgen arc is CANCELLED** (the maintainer, 2026-11-26): never touch the level-load/detect substrate, level
  generator, portals or `nPhysics.js`.

## Standing rules (all workers)

1. **ATTACK YOUR OWN BRIEF'S PREMISES.** Refutations have been the highest-value wave-1 output for
   eight sessions running. A well-evidenced refutation is a first-class deliverable. Attack your
   PRICING too: a diff-line lead is not a flip lead.
2. **Check dispositions BEFORE treating a diff as fixable**:
   `ruffle-tests/policy/*.md`
   (other suites have their own `_investigation/`), `ruffle-tests/ignored_tests.txt` and per-suite
   `ignored_tests.txt`. For pixels: the playbook's image-axis dispositions. **An ignore entry is a
   CLAIM to re-test, not a verdict.**
3. **Flash over Ruffle (the maintainer's ruling).** `output.txt` is Flash's output. When Flash and Ruffle
   disagree, match FLASH; never trade a Flash-correct pass for a Ruffle match.
   `known_failure = true` in `test.toml` means Ruffle itself fails it, so a `pass → ruffle_matched`
   move on such a test is a **REGRESSION**. Check `output.ruffle.txt`. An "ours-only line" on a
   misaligned row must be checked by CONTENT against the same block in Flash's file.
4. **`runtime_error` is the cheapest triage axis**: a crash names its own mechanism.
5. **NEVER run full suites.** Single tests only, at most `-P 2`:
   `python3 ruffle-tests/verify_output.py --tests-dir=ruffle-tests/tests/swfs/<suite> --test=NAME [--mode=graphics] --diff --verbose`.
   Bare names resolve against `avm1` ONLY. CI grades `--mode=graphics`. Always `--verbose`. A short
   argued sweep (≤ ~40 tests) is fine; scope by argument, not by volume.
6. **No pushes except your own `fanout/<your-slug>` branch.** Never push to master or any other
   branch (the maintainer approved scratch-branch delivery for cloud workers only). Never force-push.
7. Background jobs: run in the foreground, or ONE `wait`/`until` on a captured PID. Never end your
   turn waiting on a job: nothing will re-invoke you.
8. Upstream drift: a changed expected-line total, or a test absent from `_results/results_graphics.json`,
   is upstream movement, not a regression. Name it; never book drift as yield. A pixel pass→fail
   whose `max_diff` is unchanged while only `outliers` moves is tolerance drift until proven otherwise.
9. Report format: lead with **GO/NO-GO verdicts and priced flips (test names)**, then mechanism
   (owner `file:line`), evidence, refutations, and (wave 2) exact patch scope plus per-test
   before/after. **Every HOLD/NO-GO names its completion mechanism.** Close with a
   "New unclaimed leads" section, then `## LOCAL ORACLE REQUESTS` (or "none").

## Delivery (every worker; the report on the branch is the ONLY deliverable that counts)

`get_run_log` truncates long messages, so the coordinator reads your BRANCH, not your chat.

1. Write `SWFRecompDocs/plans/session33-fanout-reports/<your-slug>-report.md`.
2. Wave 1 (diagnosis): source edits are allowed only as a measured PROTOTYPE; deliver it as
   `<your-slug>-prototype.patch` (`git diff origin/master -- <source dirs>`) and then revert the
   source files so your commit holds only files under `SWFRecompDocs/plans/session33-fanout-reports/`.
   Wave 2 (implementation): commit your source changes AND
   `<your-slug>.patch` = `git diff origin/master -- <source dirs> ruffle-tests/render_canary_tests.txt`
   (plus any new fixture dirs). List every NEW file at the top of the report.
3. Delete stray generated files first: `output.actual.png`, `Recompiled*` dirs inside git-tracked
   test dirs, `_results/` edits (`git status --short` must show only your intended files).
4. `git add <files by name>` (never `-A`), commit, `git push -u origin fanout/<your-slug>`.
   A NO-GO pushes its report too. Push once at the end; an interim push of a partial report is fine
   if you are about to run something long.

## Wave-2 additional rules

- Build/run headline tests BEFORE (clean origin/master) and AFTER. Use `git diff > p.patch` +
  `git apply -R p.patch` for A/B legs (no stash needed, but no harm on your own box).
- Graphics canary: `ruffle-tests/render_canary.py` capture/compare over `render_canary_tests.txt`
  (`--timeout 5400`). Renders are byte-deterministic, so the bar is **md5 identity** outside your
  own ledger. New pipelines in `render_webgpu.c` must use `MSAA_SAMPLES`, never a literal 4. If the
  standing canary set cannot see your change class, append a covering member at EOF.
- **ALWAYS include a `regression`-suite check** near your change
  (`--tests-dir=ruffle-tests/tests/swfs/regression`). A new behaviour with no corpus test gets a
  `regression/` fixture whose expected output comes from an oracle OUTSIDE SWFRecomp (Ruffle exporter
  or Flash) — if you can't get one in the cloud, put it under LOCAL ORACLE REQUESTS.
- Self-localize edits (wrapper functions, trailing struct fields, `static` symbols); your brief
  lists which files siblings are editing. New `.c`/`.h` files must be added to `verify_output.py`'s
  source list, CMakeLists **and** the Emscripten build, or live inside an existing TU.
- Recompiler (`SWFRecomp/`) changes: rebuild and pass `--recompile` on the tests you run.
- Mode parity: if you touch `swf_core.c`, `tag_stubs.c`, or `#ifdef NO_GRAPHICS` arms, also run
  your headline tests without `--mode=graphics`.

## Text rules (both repos)

- **Commit subjects say what changed, in plain words** (`CONTRIBUTING.md` "How changes land"); slot names and session
  numbers go in the body.
- **No personal info**: write "the maintainer", never a name; repo-relative paths, never an absolute home path.
- **Never `git add -f` a SWF.** `ruffle-tests/tests/swfs/regression/<test>/*.swf` and
  `session33-fanout-reports/**/*.swf` paths are the only places for them. New regression fixtures go under
  `regression/` as real files on your branch, not only inside the patch (a text patch loses binaries).

## Grading, fixtures and landing (all waves)

- **Wave 1 of this session is mostly IMPLEMENTATION**: Your brief says IMPLEMENTATION or DIAGNOSIS; an implementation slot follows the "Wave-2 additional rules" and
  delivers a patch whatever its slug says.
- New `regression/` fixtures: a capture can become one (copy the SWF and the trace or picture, name the capture in the fixture's README line, use `stage_rect` from `regression/_lib/avm1asm.py` in generators).
- **Recompiler emission changes and AVM2 changes are graded with `categories=full`.** Say so in your report.
- Write every placeholder out before you push the report. A report with an unfilled `@NAME@` is treated as not delivered.
- **Check your report's numbers on the tree you deliver.** After your last merge of `origin/master`, run every headline row again, and only then write its number. `--recompile` after every recompiler change or merge, and rebuild `SWFRecomp/build` first.
- **Hand in early if you run long:** push a complete state with "Status: interim" at the top, then go on. Do not wait for a render canary to deliver; CI grades every picture.
- **After your final delivery, stop.** If you must deliver again, put "SECOND DELIVERY" in the first line of the report: a second push was nearly lost in s32.
- A golden that is not Flash's is never chased. Name it as a `flash_fixes` candidate with the capture, or ask for the capture. A `regression/` golden that is our own old output turns a gain into a "loss": say so.
- **A tolerance is never raised** to make a row pass.
- A define that differs per test ruins the compile cache: do not add one to a shared runtime file.

## Speed slots (new this session)

- The product runs in a browser on a real GPU; your box has neither. So measure **CPU work**: instruction counts (`valgrind --tool=callgrind`, install with apt if missing) and the renderer thread's CPU clock, with the vertices, bytes uploaded and draw calls counted. Never quote frames per second from lavapipe.
- State the benchmark movie, its size steps (so that the growth law is visible) and the build flags. Keep the generator of the movie in your report directory, so that the coordinator can time the same movie on a real GPU.
- **No graded row may move**, trace or picture, unless your brief says so.
- Browser builds take other `#ifdef` arms (`__EMSCRIPTEN__`, `BROWSER_WASM`, `OFFSCREEN_RENDER` absent). Say which arms you changed and which you could not build; the coordinator builds them locally.

## Wave 2 addendum (2026-12-25)

- **Landed since the baseline:** the table in `LEDGER.md` (session dir). `git log d69e2afb5..origin/master` has the code. Read the reports of the slots that touched your files before you edit them.
- **`MovieClip` fields are read-only:** `name`, `parent`, `depth` and `display_obj` are written with `mcSetName`, `mcSetParent`, `mcSetDepth`, `mcSetDisplayObj`; a slot of `child_mc_cache` with `clipSlotSet`. A direct write does not compile. Look clips up with `clipNameNext`, `clipNamedChildNext`, `clipChildNext`, `clipEntryNext`, not with a scan.
- **Renderer slots of wave 1 still to land:** `w1-high-scan-cost` (scan rectangles become bands), `w1-gpu-uploads` (pass state, uploads), `w1-high-text` (glyphs on the 4 x 4 grid), `w1-clip-masks` (`scrollRect`, turned masks). They will move `render_webgpu.c` and `tag.c`. Merge `origin/master` before your final checks.
- **One final delivery.** Do not push again after the report says final, not even to remake the patch: the coordinator merges three ways and needs no patch against the newest master.
- **Archiving takes only files whose name starts with your slug.** Put everything beside your report under `<slug>/` or `<slug>-*`.
- Captures of this session: `wave-1-captures/` and `pre-launch-oracles/`, both in the session dir, plus `wave-2-captures/` as they come.

## Do not delete files in a cloud session (added 2026-12-25)

Three sessions stopped for hours on a permission prompt. Each had called `rm` on a path with a shell variable in it. Nobody is there to answer a prompt.
So plan the work without removals: give each run a new output directory (`run1`, `run2`), stage files by name instead of cleaning the tree first, and leave old build output where it is.
If a removal is really needed, leave it to the end and name it in the report for the coordinator.

## Wave 3 addendum (2026-12-25)

- Everything in the wave 2 addendum still holds. Landed since: `LEDGER.md` #14 to #22. Text at HIGH is scanned, `draw()` of AVM2 follows `stage.quality`, uploads send only what changed.
- `DisplayObject.instance_name` and `sprite_display_list` become read-only with `w2-clip-tables` (use `dlSetName`, `dlSetList`, `dlEntryCopy`).
- **Still to land, all in or near `render_webgpu.c` and `tag.c`:** `w1-high-scan-cost`, `w1-clip-masks`, `w2-definefont4`. Merge `origin/master` before your final checks.
- Slugs start with `w3-`: the coordinator's watcher waits for `<slug>.patch` as well as for the report.
- Captures of this wave appear in `wave-3-captures/`. Ask early: push an interim report with the SWF and the request in its first lines.
- **On Dawn and rows:** `avm2/stage3d_texture_bytearray_compressed_alpha` differs on some GPUs and passes on CI; `regression/avm2_gradient_focal_steps` is red by one pixel on purpose.

## Wave 4 addendum (2026-12-25)

- Everything in the wave 2 and 3 addenda still holds. Landed since: `LEDGER.md` #23 to #33: the HIGH scan runs in the fragment shader, blend modes work in Flash's integers (`EXACT_BLEND`), morphs are scanned from paths, bitmap tables hold premultiplied colours.
- **Still to land:** `w1-clip-masks`, `w3-draw-text`, `w3-morph-scan` SECOND, `w3-fill-paints` SECOND, `w2-definefont4` THIRD (all in or near the renderer), `w3-delete-property`, `w3-place-memory` (`action.c`, `object.c`, `tag.c`).
- Captures of this wave appear in `wave-4-captures/`. Slugs start with `w4-`: deliver `<slug>.patch` as well.

## Wave 5 addendum (2026-12-25)

- Everything in the addenda for waves 2 to 4 still holds. Landed since: `LEDGER.md` #34 to #48. At HIGH a pixel is added up once for the whole scene, AVM1 clips made by scripts take `scrollRect`, copies in loaded movies run in Flash's order, enlarged bitmaps are filtered in Flash's integers, gradients of the HIGH scan are drawn as bands.
- **Still to land when you start:** `w4-scene-subpixels` SECOND (`hqs_*`, field borders), `w4-cached-low` SECOND (cached clips, `CXFORM_OUT`, AVM1 `draw` with a colorTransform), `w2-enterframe-goto` SECOND (`action_queue.c`), `w2-definefont4` FIFTH (`avm2_text.c`, the cff ink). Merge master again before your final report.
- Captures of this wave appear in `wave-5-captures/<slug>/`. Slugs start with `w5-`: deliver `<slug>.patch` as well.
- A Flash capture made with the pin stub may differ from the movie run as the projector's root: `w4-scene-subpixels` found 9 of 16 sub-pixels against 10. Say for every capture how it was taken.

## Wave 7 addendum (2026-12-25)

- Everything in the addenda for waves 2 to 5 still holds. Landed since: `LEDGER.md` #49 to #57.
- **Landing while you start:** `w5-version-edges` (edges by the SWF version of the ROOT movie: 16.16 fixed point up to version 12, float from 13; `rendering/root_version.h`), `w5-text-runtime` ("advanced" text, text masks), `w2-enterframe-goto` THIRD (loads and gotos in loaded movies), then `w6-edge-switch` (both ways of drawing edges in browser builds). Merge master before your final checks.
- **How a picture was taken decides its edges.** `run_image.py` is a root of version 13. For a movie of version 12 or less take `direct_shot.py`, or without the window pin `coord-scripts/nopin.py`. Rows whose golden came through the wrapper are listed in `ruffle-tests/wrapper_goldens.txt`.
- Captures of this wave appear in `wave-7-captures/<slug>/`. Slugs start with `w7-`: deliver `<slug>.patch` as well.
- After a change of `tag.c` or the renderer a browser build must still link: `bash SWFRecomp/scripts/build_test.sh graphics/three_boxes wasm --graphics`, if you can install emcc.
