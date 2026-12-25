# s32 w2-input-picks: mouse picks on the art, the whole hit area of a button, and five sets of oracle probes

**NEW files:** this report, `w2-input-picks.patch`, and `w2-input-picks-oracle/` (`make_probes.py` and 11 movies, each `test.swf` + `test.toml`). No new source file, no new fixture.
Base `origin/master` `f774a516`. Upstream Ruffle read at `8ac301c9348f11229d988b301eec4727d758e2fe`; the tests were downloaded at the same SHA.

**CI needs `categories=full`** (the recompiler changes) **and both modes** on the final grade. `verify_output.py` changes by two lines.

## Verdicts

| item | verdict |
|---|---|
| 1. Pick a button-mode clip on its glyphs and shapes | **GO, landed.** `DefineTextTest` goes from 4 wrong lines to 3 and stays `ruffle_matched`. **It cannot pass with its present `input.json`**; with one `Wait` added it passes (measured) |
| 1b. Cost of one mouse move | same as before: 11.8 ms against 12.4 ms with 300 button-mode clips |
| 2. Hit area of a button = union of its HIT records | **GO, landed**; no corpus row changes |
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
(it has neither buttons nor input). Of these, 69 are in `regression/`. Compiled with `SWFRECOMP_OPT_LEVEL=-O0` to save time; `DefineTextTest`, `ButtonEventsTest`, `ButtonPropertiesTest` and `button_test1` repeated at `-O2` with the same result.

| leg | rows | compared with | changed by this patch |
|---|---|---|---|
| graphics, with images | 393 | committed CI results; the clean tree for the 13 rows that differ and the 14 that CI does not have yet | `DefineTextTest` only (+1 line) |
| graphics, final code | 269 (all but avm2) | the leg above | none |
| no-graphics, final code | 393 | the same as the first | `DefineTextTest` only (+1 line) |

The 124 avm2 rows ran in graphics before the last two edits (cost, loaded movies); after them only `mouse_pick_loader_avm1`, the AVM1-under-AVM2 pick, ran again there (pass), and all 124 ran in no-graphics.

**Regression suite and canary.** The 69 `regression/` rows: no change in either mode. Render canary with `--recompile`, clean tree against final code: 251 tests, **314 of 314 images identical** (`-O0` on both sides), no status change.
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

**The pick** (`SWFModernRuntime/src/actionmodern/action.c`). `mc_pick_covers_ng` (:89878) walks what the clip shows under its current matrices: `pickClip` (:89836), `pickDisplayList`, `pickEntry` (:89725).
Shapes, morphs and static text use `ng_hitTestShapeChar`, the function behind `hitTest(x, y, true)`. The drawing API uses `drawingCoversStagePx` (:36287), cut out of the `hitTest` arm so that both share it.
Text fields, bitmaps and videos count with their box. Masks and invisible children never hit; a clip's own mask and the masks in its display list limit it.
`mc_hit_covers_ng` (:90271) puts `hitArea` in front. Press, release, roll over and out, the hover claim of `tag.c`, and the end of a Tab hover use it.

**What still uses the box** of `mc_get_pixel_aabb_ng`: focus by click (`click_focus_scan`), text fields, clips without handlers of their own, and the first look of the AVM1-under-AVM2 pick (which then checks handlers with the exact pick).

**The hit area** (`SWFRecomp/src/swf.cpp`). Every HIT record is kept (:7898). A sprite as a record is replaced by the characters of its first frame, matrices composed (`expandHitRecord` :8126); before, a sprite record gave no hit area.
The first piece stays in `tagDefineButton`, so a button with one shape record emits what it did. A longer list goes into `button_N_hits[]` and `tagSetButtonHits` (`tag.c` :17483).
`button_hit_area_covers` (:6687) tests the union, and `button_hit_area_bounds` (:6726) gives the union box to the focus rectangle and to the size of a button without art. Text and text-field records count now. A nested button
used as a record keeps the matrix of the outer record; before, it was dropped.

**Loaded movies.** The matrix ids of HIT records are rows of the defining movie's table, but a pure AVM1 load read them from the root's. `button_hit_td` (:17472) keeps the right table per button, which also replaces the special case that
AVM1-under-AVM2 had. `verify_output.py` :2325 declares the new table for child movies; without it a child movie with such a button did not compile.

Checked with a movie I wrote (two shapes 50 px apart plus a sprite of two shapes; seven points, four of them on the art): all four respond, alone and loaded into a clip on the timeline. Clean master responds to the first only. This is
not a fixture, since no outside oracle has judged it.

## Cost of one mouse move

Three movies of 300 clips, each clip holding four one-shape sprites; 200 moves, `-O2`, no picture, best of five runs, the run without moves subtracted.

| movie | before | first version | landed |
|---|---|---|---|
| 300 button-mode clips in a grid | 12.4 ms | about 23 ms | **11.8 ms** |
| 300 button-mode clips on one spot | 12.0 ms | about 16 ms | **10.6 ms** |
| 300 clips without handlers | 10.7 ms | not measured | **10.7 ms** |

The first version searched the clip table once for every nested sprite. `pickBegin` (:89793) now makes one pass that notes which clips have children, and one pass serves a whole loop of picks in which no script runs.
Most of the 12 ms is older: `swf_name_match` takes 47 % of the instructions, under `findOrCreateMovieClip` and `ng_findDisplayEntryByName`. The cost grows with the square of the clip count: with 1000 clips, master needs over 27 ms per move.

## Not settled by any capture

- A **button inside a button-mode clip**: Ruffle picks it on the state it shows, the old box counted its hit area. We accept either. *Unverified.*
- A **mask inside a sprite that is a HIT record** neither hits nor clips. *Unverified.*
- Ruffle picks text with `CSMTextSettings` on its box; we use the glyphs. *Unverified.*

## EXPECTED-FLIP LEDGER

- **Trace, status:** none, in either mode.
- **Trace, lines:** `from_gnash/misc-ming.all/DefineTextTest`, 12 to 13 matching lines, stays `ruffle_matched`.
- **Pixels:** none.
- **If the `Wait` is added to that row's `input.json`:** `DefineTextTest` rm to pass, both modes.

The committed CI results are older than this base, so CI will also show what wave 1 did: `edittext_onscroller`, `DragDropTest`, `NetStream-SquareTest`, `PrototypeEventListeners` and `key_event_test` to pass, and new line counts in
`sprite_dropTarget`, `ButtonEventsTest`, `ButtonPropertiesTest` and `KeyEventOrder`. In the pixels, `avm2/mouse_pick_dobj_mask` and `avm2/mouse_pick_non_interactive_dobj_mask` pass here and `visual/avm2_button_scroll_rect` has 54 outliers
against 51. The clean tree gives the same on this box in all of these, so none of them comes from this patch.

## New unclaimed leads

1. **A button in a movie loaded into a `createEmptyMovieClip` clip never responds to the mouse**, on master too, even with one HIT record. The same movie loaded into a clip placed on the timeline works.
2. Handlers that a clip inherits from a registered class do not make it a candidate for roll and press: `actionMCHasButtonHandlers` reads own properties. *Read in the code, not run.*
3. The hover claim in `tag.c` ignores `hitArea` (`actionMCMouseInsidePick`). *Read, not run.*
4. In `hidden_clip` our build sends `MovieClip.prototype.onLoad` to the root but no `onEnterFrame` from the prototype to any clip, the placed and the made one included; the capture will show whether Flash does. In `on_scroller`, `arguments.length` reads undefined inside our `onScroller` call.
5. The square cost above: a cached clip per display-list entry in `resolveMCDisplayEntry` and `findOrCreateMovieClip` would remove most of it.

## Not finished

- `DefineTextTest` to pass: the one `Wait`, upstream or as a golden fix by the coordinator.
- The hit-area union has no fixture: the oracle has no mouse input.
- Items 3 and 4 wait for the captures below.

## LOCAL ORACLE REQUESTS

All in `w2-input-picks-oracle/`, built by `make_probes.py`. None needs a mouse. All 11 run to the end in our build (no-graphics); none has run in Flash. Every movie ends with `// Done`.

| movie | answers | how to run |
|---|---|---|
| `hidden_clip` | does `_global` print for `onEnterFrame`, `onKeyDown`, `onKeyUp`, and in what order beside a placed and a made clip | `run_trace.py <dir> --type A --type-after "press now"`; one key only |
| `on_scroller` | 21 steps, each followed by two frames that do nothing: `scroll` up, same value, there and back, out of range; `text` longer, shorter, too short to scroll; reading `maxscroll` first; `hscroll`; `_height`; `wordWrap`; `replaceText`. Prints each call and the state at the end of the script and in the next frame | `run_trace.py <dir>` |
| `on_unload_sv5` to `sv8` | an `onUnload` with a bare `getDepth()` that then sets a variable: handler defined in the child, defined on the root, and on a clip removed by `removeMovieClip` | the same |
| `strokes_slopes` | lines of 1:2, 45 and 135 degrees, widths 1, 2, 3, 10 and 6 at 30 % scale, 16 positions each, top and bottom edge; the scan of `avm1_hittest_strokes` | the same; 480 lines |
| `strokes_caps_joins` | caps none, round, square past the end of a line and off its axis; a line of no length; miter (limits 1, 3, 10), round and bevel joins at a right and a sharp corner | the same |
| `curve_bounds_sv6` to `sv8` | `getBounds`, `getRect`, `_width`, `_height` of a curve without a stroke and with widths 0, 2, 10, with and without `beginFill` | the same |
