# s32 w2-input-picks: mouse picks on the art, the whole hit area of a button, and five sets of oracle probes

**NEW files:** this report, `w2-input-picks.patch`, and `w2-input-picks-oracle/` (`make_probes.py` and 14 movies, each `test.swf` + `test.toml`, three with `input.json`). No new source file, no new fixture.
**Already on master:** the coordinator landed this patch as `e2d395c6` while the last checks ran, and the code on this branch equals master's. The patch file is the diff of that commit against its parent `ff5d1ff5`. Do not apply it again; what is still new here is this report and the probes.
Tested on `f774a516` (round 1) and again after merging `ae76aa8f` (round 2). The `file:line` references are for `7201a51d`. Upstream Ruffle read at `8ac301c9348f11229d988b301eec4727d758e2fe`; the tests were downloaded at the same SHA.

**CI needs `categories=full`** (the recompiler changes) **and both modes** on the final grade. `verify_output.py` changes by two lines.

## Verdicts

| item | verdict |
|---|---|
| 1. Pick a button-mode clip on its glyphs and shapes | **GO, landed.** `DefineTextTest` goes from 4 wrong lines to 3 and stays `ruffle_matched`. **It cannot pass with its present `input.json`**; with one `Wait` added it passes (measured) |
| 1b. Cost of one mouse move | same as before: 11.8 ms against 12.4 ms with 300 button-mode clips |
| 2. Hit area of a button = union of its HIT records | **GO, landed**; no corpus row changes. `run_trace.py --mouse` (new on master) can now confirm it: probe `button_hit_union` |
| 2b. HIT matrices of a button in a loaded AVM1 movie | **GO, landed**: they were read from the root movie's table. Found while testing item 2 |
| 3. `onScroller` from other causes, hidden clip, `onUnload` | nothing changed, as asked; probes built |
| 4. Strokes: slopes, caps, joins, bounds of a curve | nothing changed, as asked; probes built |

## Before and after, same box

Before = a worktree of clean `origin/master` with its own recompiler. After = this patch. All with `--recompile`.

| row | mode | before | after |
|---|---|---|---|
| `misc-ming.all/DefineTextTest` | graphics | rm, 12 of 16 lines | rm, 13 of 16 |
| `misc-ming.all/DefineTextTest` | no-graphics | rm, 12 of 16 | rm, 13 of 16 |
| the same with one `Wait` added to a copy of `input.json` | graphics | not run | **pass** |
| `misc-ming.all/ButtonEventsTest` | both | rm, 676 of 679 | the same |
| `misc-ming.all/ButtonPropertiesTest` | both | rm, 12 of 23 | the same |

**Gate.** 393 rows: every row with an `input.json`, every AVM1 row that calls `hitTest`, the 44 with several HIT records or one that is not a shape, and every button, focus, drag and `hitArea` row of all suites except `from_avmplus`
(it has neither buttons nor input). Of these, 69 are in `regression/`. Round 1 was compiled with `SWFRECOMP_OPT_LEVEL=-O0` to save time; `DefineTextTest`, `ButtonEventsTest`, `ButtonPropertiesTest` and `button_test1` repeated at `-O2` with the same result.

| leg | rows | compared with | changed by this patch |
|---|---|---|---|
| graphics, with images | 393 | committed CI results; the clean tree for the 13 rows that differ and the 14 that CI does not have yet | `DefineTextTest` only (+1 line) |
| graphics, final code | 269 (all but avm2) | the leg above | none |
| no-graphics, final code | 393 | the same as the first | `DefineTextTest` only (+1 line) |
| **round 2**, graphics, with images, `-O2` | 394 | committed CI results | trace: `DefineTextTest` only (+1 line). Pixels: no status change; `acid/acid-morph` has 176 outliers against 179 in CI, and 176 too in the tree without the patch (`ff5d1ff5`) on this box |
| **round 2**, no-graphics, `-O2` | 394 | committed CI results | `DefineTextTest` only (+1 line) |

Round 2 has one row more, `regression/avm1_drag_pick_up_again`, which CI had not graded: it passes with and without the patch.

The 124 avm2 rows ran in graphics before the last two edits (cost, loaded movies); round 2 ran all 124 again in both modes.

**Regression suite and canary.** The 69 `regression/` rows: no change in either mode. Render canary with `--recompile`, clean tree against final code: 251 tests, **314 of 314 images identical** (`-O0` on both sides), no status change. The canary was not repeated in round 2.
AddressSanitizer (leak check off): no report on `ButtonEventsTest` and on the loaded-movie check below. `tag.c` and `action.c` also compile without `OFFSCREEN_RENDER`, as the browser build takes them; no WASM build was made.

## `DefineTextTest`

| line | golden | before | after |
|---|---|---|---|
| `clicks` | 2 | 15 | 7 |
| `mouseInOut` | 4 | 2 | **4** |
| 2 totals | | differ | differ, because `clicks` still fails |

The last five clicks are at (135, 326). The file moves the pointer to (1, 1) and the next event is already a click, in the same tick. The movie advances on that move, but its frame runs only at
the next tick, so the clicks reach the clip that the last frame shows. In Flash a frame ran in between. **What the file needs:** one `{"type": "Wait"}` directly after `{"type": "MouseMove", "pos": [1, 1]}`
(it becomes event 26, counted from 0). It belongs upstream; no present entry of `flash_fixes/fixes.json` patches an `input.json`, and I did not check whether the tool can.

## Mechanism

**The pick** (`SWFModernRuntime/src/actionmodern/action.c`). `mc_pick_covers_ng` (:91629) walks what the clip shows under its current matrices: `pickClip` (:91587), `pickDisplayList`, `pickEntry` (:91476).
Shapes, morphs and static text use `ng_hitTestShapeChar`, the function behind `hitTest(x, y, true)`. The drawing API uses `drawingCoversStagePx` (:37503), cut out of the `hitTest` arm so that both share it.
Text fields, bitmaps and videos count with their box. Masks and invisible children never hit; a clip's own mask and the masks in its display list limit it.
`mc_hit_covers_ng` (:92022) puts `hitArea` in front. Press, release, roll over and out, the hover claim of `tag.c`, and the end of a Tab hover use it.

**What still uses the box** of `mc_get_pixel_aabb_ng`: focus by click (`click_focus_scan`), text fields, clips without handlers of their own, and the first look of the AVM1-under-AVM2 pick (which then checks handlers with the exact pick).

**The hit area** (`SWFRecomp/src/swf.cpp`). Every HIT record is kept (:7898). A sprite as a record is replaced by the characters of its first frame, matrices composed (`expandHitRecord` :8103); before, a sprite record gave no hit area.
The first piece stays in `tagDefineButton`, so a button with one shape record emits what it did. A longer list goes into `button_N_hits[]` and `tagSetButtonHits` (`tag.c` :17589).
`button_hit_area_covers` (:6795) tests the union, and `button_hit_area_bounds` (:6834) gives the union box to the focus rectangle and to the size of a button without art. Text and text-field records count now. A nested button
used as a record keeps the matrix of the outer record; before, it was dropped.

**Loaded movies.** The matrix ids of HIT records are rows of the defining movie's table, but a pure AVM1 load read them from the root's. `button_hit_td` (:17578) keeps the right table per button, which also replaces the special case that
AVM1-under-AVM2 had. `verify_output.py` :2325 declares the new table for child movies; without it a child movie with such a button did not compile.

Checked with a movie I wrote (two shapes 50 px apart plus a sprite of two shapes; seven points, four of them on the art): all four respond, alone and loaded into a clip on the timeline. Clean master responds to one of the
four. This is not a fixture, since no outside oracle has judged it; the probe `button_hit_union` asks Flash.

## Cost of one mouse move

Three movies of 300 clips, each clip holding four one-shape sprites; 200 moves, `-O2`, no picture, best of five runs, the run without moves subtracted.

| movie | before | first version | landed |
|---|---|---|---|
| 300 button-mode clips in a grid | 12.4 ms | about 23 ms | **11.8 ms** |
| 300 button-mode clips on one spot | 12.0 ms | about 16 ms | **10.6 ms** |
| 300 clips without handlers | 10.7 ms | not measured | **10.7 ms** |

The first version searched the clip table once for every nested sprite. `pickBegin` (:91544) now makes one pass that notes which clips have children, and one pass serves a whole loop of picks in which no script runs.
Most of the 12 ms is older: `swf_name_match` takes 47 % of the instructions, under `findOrCreateMovieClip` and `ng_findDisplayEntryByName`. The cost grows with the square of the clip count: with 1000 clips, master needs over 27 ms per move.

## Not settled by any capture

- A **button inside a button-mode clip**: Ruffle picks it on the state it shows, the old box counted its hit area. We accept either. *Unverified; probe `clip_pick`.*
- A **mask inside a sprite that is a HIT record** neither hits nor clips. *Unverified; probe `button_hit_odd_records`.*
- Ruffle picks text with `CSMTextSettings` on its box; we use the glyphs. *Unverified.*

## EXPECTED-FLIP LEDGER

- **Trace, status:** none, in either mode.
- **Trace, lines:** `from_gnash/misc-ming.all/DefineTextTest`, 12 to 13 matching lines, stays `ruffle_matched`.
- **Pixels:** none.
- **If the `Wait` is added to that row's `input.json`:** `DefineTextTest` rm to pass, both modes.

The CI results that round 2 was compared with already contain wave 1, so nothing else should move because of this patch.

## New unclaimed leads

1. **A button in a movie loaded into a `createEmptyMovieClip` clip never responds to the mouse**, on master too, even with one HIT record. The same movie loaded into a clip placed on the timeline works.
2. Handlers that a clip inherits from a registered class do not make it a candidate for roll and press: `actionMCHasButtonHandlers` reads own properties. *Read in the code, not run.*
3. The hover claim in `tag.c` ignores `hitArea` (`actionMCMouseInsidePick`). *Read, not run.*
4. In `hidden_clip` our build sends `MovieClip.prototype.onLoad` to the root but no `onEnterFrame` from the prototype to any clip, the placed and the made one included; the capture will show whether Flash does. In `on_scroller`, `arguments.length` reads undefined inside our `onScroller` call.
5. The square cost above: a cached clip per display-list entry in `resolveMCDisplayEntry` and `findOrCreateMovieClip` would remove most of it.

## Not finished

- `DefineTextTest` to pass: the one `Wait`, upstream or as a golden fix by the coordinator.
- The hit-area union and the clip pick have no fixture yet. The three mouse probes become `regression/` fixtures once captured: copy the directory and add the capture as `output.txt`.
- Items 3 and 4 wait for the captures below.

## LOCAL ORACLE REQUESTS

All in `w2-input-picks-oracle/`, built by `make_probes.py`. The first three replay their `input.json` with the mouse; the others need no mouse. All 14 run to the end in our build (no-graphics); none has run in Flash. The others end with `// Done`.

| movie | answers | how to run |
|---|---|---|
| `button_hit_union` | is the hit area the union of the HIT records? Two squares and a sprite of two; six points, two of them in gaps. We answer at (20,20), (70,20), (20,70), (60,70) | `run_trace.py <dir> --mouse --type-after ready` |
| `button_hit_odd_records` | a sprite with a mask as a HIT record (points at 15, 25 and 35 px), and a nested button as a HIT record: where is it hit? We answer at (25,20), (35,20) and (70,140) | the same |
| `clip_pick` | a button-mode clip: the gap between two squares, an invisible child, a button inside (its UP state at (20,70), its hit area at (60,70)), and a clip behind a `setMask` mask. We answer at (20,20), (60,20), (20,70), (60,70) for the first clip and (20,130) for the second | the same |
| `hidden_clip` | does `_global` print for `onEnterFrame`, `onKeyDown`, `onKeyUp`, and in what order beside a placed and a made clip | `run_trace.py <dir> --type A --type-after "press now"`; one key only |
| `on_scroller` | 21 steps, each followed by two frames that do nothing: `scroll` up, same value, there and back, out of range; `text` longer, shorter, too short to scroll; reading `maxscroll` first; `hscroll`; `_height`; `wordWrap`; `replaceText`. Prints each call and the state at the end of the script and in the next frame | `run_trace.py <dir>` |
| `on_unload_sv5` to `sv8` | an `onUnload` with a bare `getDepth()` that then sets a variable: handler defined in the child, defined on the root, and on a clip removed by `removeMovieClip` | the same |
| `strokes_slopes` | lines of 1:2, 45 and 135 degrees, widths 1, 2, 3, 10 and 6 at 30 % scale, 16 positions each, top and bottom edge; the scan of `avm1_hittest_strokes` | the same; 480 lines |
| `strokes_caps_joins` | caps none, round, square past the end of a line and off its axis; a line of no length; miter (limits 1, 3, 10), round and bevel joins at a right and a sharp corner | the same |
| `curve_bounds_sv6` to `sv8` | `getBounds`, `getRect`, `_width`, `_height` of a curve without a stroke and with widths 0, 2, 10, with and without `beginFill` | the same |
