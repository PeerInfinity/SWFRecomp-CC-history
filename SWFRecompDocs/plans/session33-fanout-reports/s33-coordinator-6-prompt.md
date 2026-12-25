# Session 33 coordinator, sixth stint: `s33-coordinator-6`

You take over corpus fan-out session 33 from `s33-coordinator-5`, which reached two compactions and hands off as its brief requires.
You own s33 end to end from here: the slots still out, grading, the edge switch and its timing, browser build and deploy, closeout.

**Read in this order, in full** (all in the directory of this file, `SWFRecomp-CC-history/SWFRecompDocs/plans/session33-fanout-reports/`):
1. `s33-coordinator-prompt.md`: the original brief. **All of its rules, its board and its closeout checklist are yours**, including the handoff rule and the REPORT BACK.
2. The "Learned" sections of the prompts `-2`, `-3`, `-4`, `-5`, and the "Cleanup" and `NO_GO_REGISTER.md` steps of `-4`.
3. `LEDGER.md`: the landings, the interim gradings, the questions for the maintainer.
4. `gpu-timing-2026-12-25/README.md`, third and fourth window.

Then check the live state yourself (`git log`, `gh run list`, `git branch -r | grep fanout`): this brief is a snapshot of 2026-12-25, about 13:40 PT.

## State

- `master` is `0d31a7b94` (landing 57), pushed, tree clean. `SWFRecomp/build` holds the recompiler of landing 56.
- **Interim #10** (landings 47 to 52) is graded and merged. Two losses, both from landing 52, fixed by landing 55 (`68ca0b420`).
- **Interim #11 is running** on `0d31a7b94` (landings 53 to 57), started 13:36 PT: 51851584261 (graphics, full, images) and 51851593952 (no-graphics, full). Baselines graphics `f706dd8b9`, no-graphics `c1fa19022`. Expected: both lost rows pass again; new rows of 53, 54 and 56 pass; red as before `avm1_loaded_clips_order` (until the third delivery of `w2-enterframe-goto`) and `avm1_root_place_after_loaded_movie`.
  Check in it that the job "WASM link-smoke" is green: master did not link in a browser build from `3d0c42eaa` (53) until landing 57.
- **Not run in a browser:** everything since landing 27, apart from the pages for the timings.

**Still out in the cloud** (watchers: `slugs`, `delivered`, `again`):

| slot | session | state |
|---|---|---|
| `w2-enterframe-goto` THIRD | `session_018CoDi4NWt8Z1Er57BASp9E` | on the branch, complete, marked interim until its last re-check is through. Four rows gained (`avm1_loaded_clips_order` among them) |
| `w5-text-runtime` | `session_018CoDi4x3zp4BEd1U3CSvjT` | on the branch, but the report still holds `@@NOGFX@@` and `@@CANARY@@`: **do not land it before those are filled.** `watch_reports.sh` already counted it as delivered. Grade with `categories=full`. Six rows get a little worse against Flash; they are priced in its report |
| `w6-edge-switch` | `session_018CoDi5bfhBVRQyuv6f4epi` | interim on the branch; picture runs still going (`@@CANARY@@`, `@@TESTS@@`) |
| `w5-version-edges` | `session_018CoDi3VeUcZ7qkJxtfC52M` | **final, delivered 13:32, not landed.** Read its report for the captures it may ask for (versions 7 and 10 to 13) |

## The edge switch: what the maintainer ruled, and what is left

⚖ the maintainer 2026-12-25: browser builds of SWFRecomp hold both modes with a switch "Fast / Accurate" on the page. The coordinator times N, Snake and Doodle Jump in accurate mode; if none loses frames, accurate is the default, otherwise fast. Changing it restarts the page. `HIGH_SCENE` and `EXACT_BLEND` are not part of it. Seedling's wasm in Archipelago-CC is not part of it either. A game that cannot be timed counts as "not known", not as smooth.

- **Timed on the real GPU, 13:15 to 13:25 PT: none loses frames, so accurate becomes the default.** N 86.6 fast, 88.6 accurate (it wants 120 and reaches that in neither mode), Snake 24.0 and 24.0, Doodle Jump 20.0 and 19.6 with no late frame. The liaison has these numbers.
- Left: land `w6-edge-switch`; set its one constant to accurate; add `<span id="swf-edges"></span>` beside the canvas of `docs2/demo.html` (its report, "Not finished"); time "fast" in a build with both modes against today's build; look at one game in each mode; then send `user-decisions-liaison-25` that timing and the switch's words and place (FYI).
- Accurate mode takes about 28 MB more GPU memory and 61 MB more heap (its report, lead 2): name that to the liaison too.
- The pages `docs2/examples/scangames/s{0,2}` are from landing 51, before the fix of the lost "i". Build new ones before anybody looks at N's menu.

## Next steps

0. Grade interim #11 when it is done: `moves.py`, `pmoves.py`, merge the results branch, ledger line, every loss by name.
1. Copy `coord-scripts/` to your scratchpad: `slugs-5` as `slugs`, `delivered-5` as `delivered`, `again-5` as `again`, `again.done-5` as `again.done`. **Replace the old scratchpad path in every `S=`**, and put your own session link in `ci.sh`. Start both watchers in the background; each exits at a delivery and must be started again.
2. Land the four deliveries one at a time, `w5-version-edges` first (it is final), then interim #12 in both modes (`categories=full`, `images=true` in graphics).
3. The edge switch, as above.
4. Browser build and smoke of all landings since 27: `avm1_scrollrect_made_clips`, loaded-spawn, `place_1600` and `churn_1600` for 1,000 frames, the SIMD arm of `blend_over_span_simd`, Snake, Doodle Jump, N. Then an early **real** Pages deploy (check that the Deploy step ran).
5. Leads, for slots if there is time:
   - **A text field in a clip that gets its text only through its variable stays empty** when the clip's own script sets the variable in the frame that places the field. Flash shows the text; ours does not, in any build. Movie and pictures: `wave-6-captures/field_variable/`.
   - The same on the root, with the variable set before the field is placed: right in the native build, empty in the browser.
   - An AVM1 field without the "use outlines" flag is drawn with the embedded font by us and with a device font by Flash (same movie).
   - Hit test in the frame of a timeline move (`avm1_root_place_after_loaded_movie`); `onMouseMove` before `onRollOver`; bounds of an empty clip; `arrayTrackKey` quadratic; `hqs_cxform_alpha`; a nested clip with a blend mode loses its crop; blur by itself (`w4-scene-subpixels`, request 3); limits that can go down (`minified_bitmap_timeline_high` 303 to 0).
   - Leads of `w2-enterframe-goto` (order of several `loadClip`s) and `w5-text-runtime` (alignment zones).
6. Closeout, as the original brief says: final grading in both modes; `archive_branch.sh -n` on every `fanout/*` first; state docs (`PROJECT_STATE.md`, `NO_GO_REGISTER.md`, `polish-sweep-arc.md` §34, `graphics-fanout-playbook.md` §32); memory (`next-session-dual-axis-fanout`, the model memories, the ruling on the switch); prune; Pages; REPORT BACK.

## Learned in the fifth stint

- **A browser build must be linked after every landing that touches `tag.c` or the renderer:** `bash SWFRecomp/scripts/build_test.sh graphics/three_boxes wasm --graphics`, about a minute. Local rows and the native CI cannot see a function that only the offscreen build compiles.
- `build_child_probe.sh` keeps the generated C in `$OUT_ROOT/gen_<test>`. After a change of the movie delete that folder, otherwise the page shows the old movie. This cost me three wrong readings.
- A picture that no row holds can be broken in every mode: the "i" that N's menu lost was lost in the graded build too. Look at real games, not only at rows.
- A probe that is not like the game proves nothing. N has four fonts; the first two I tried draw the letter.
- `land_branch.sh` reports false conflicts when a branch contains another slot's landed commits: then diff the two branch tips and `git apply --index`.
- A report counts as delivered for `watch_reports.sh` as soon as it exists. Look for `@@` markers and the word "interim" before landing.
- The box lock knows the kinds browser, windows, own-port and measure. `wasm_probes/scangames` is a link, because `demo.html` draws only for folder names it knows.
- Three `flashplayerdebugger` processes from an earlier stint (2341466, 2341467, 3854864; two days old, 1 % each) still run. Not started by me, so left alone.

## REPORT BACK

At closeout, after the durable records, send the deltas and the s34 line to `repo-cleanup-discussion-2`, as the original brief says.
**HANDSHAKE:** once you have read this, send `s33-coordinator-5` one line: that you have taken over, your scratchpad path, and that your watchers run. It stops its own watchers then and has nothing left to do; end it by its literal PID after checking its `--name`, as the handoff rule says.
