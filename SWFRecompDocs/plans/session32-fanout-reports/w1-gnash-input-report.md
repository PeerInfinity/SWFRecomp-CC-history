# s32 w1-gnash-input: rows whose test sends mouse or key input

**NEW files:** only this report and `w1-gnash-input.patch`. No new source file, no new fixture.
Patch base `origin/master` `312af8e3` (work and full gate on `da00181c6`, then rebased without conflicts; see "Rebase check"). Upstream Ruffle read at `8ac301c93`; tests downloaded at the same time.

**CI needs `categories=full`**: one AVM2 rule and one recompiler emission rule changed. Run both modes on the final grade.

## Verdicts

| row | verdict | what decides it |
|---|---|---|
| `misc-ming.all/key_event_test` | **GO, rm → pass** | rule 1 |
| `misc-ming.all/PrototypeEventListeners` | **GO, rm → pass**; priced loss: `PrototypeEventListeners__fp10` pass → fail | rule 2 |
| `misc-ming.all/DragDropTest` | **GO, rm → pass** | rule 3 |
| `avm1/edittext_onscroller` | **GO, rm → pass** | rule 4 |
| `misc-ming.all/ButtonEventsTest` | rules landed, 13 lines → 3; **pass with a golden fix** (below) | rules 5, 6 |
| `misc-ming.all/ButtonPropertiesTest` | rules landed, 19 lines → 11 (10 are blanks missing at line ends, 1 is unreachable); stays rm | rules 5, 7 |
| `avm2/sprite_dropTarget` | rule landed, 15 lines → 2; stays rm | rule 8 |
| `misc-ming.all/KeyEventOrder` | 20 lines → 2; stays rm | rule 1 |
| `misc-ming.all/DefineTextTest` | NO-GO | two causes, one of them the input file |
| `avm1/movieclip_library_state_values` | NO-GO | both lines come from the recording host |

**No harness change.** `verify_output.py` and Ruffle's runner give the same events to the same tick (`tests/input-format`,
`tests/framework`: each tick runs the frame, then feeds events up to the next `Wait`). None of these diffs is harness timing.

### The priced loss

`PrototypeEventListeners__fp10` grades a Flash 10 recording: `PASSED: countMC == 4`, and no `_global.onMouseDown` line. Flash 10 has no hidden
clip (rule 2). Flash 11 and Flash 32 have it, and the bare row grades the Flash 11 recording. The brief says to grade against FP32 and never against a player-version variant. The two rows cannot
both pass without a player-version switch, and that step is deferred (`NO_GO_REGISTER.md` §1c). Precedent: `action_execution_order_test__fp9` in s31.

## Rules

Rule numbers are used in the tables above.

1. **`onClipEvent` key and mouse handlers run newest clip first.** They ran in depth order.
   `tag.c` `clip_event_flag_collect` / `dispatch_clip_event_flag`: collect the clips, sort by `place_seq` descending, then fire; a clip removed by an
   earlier handler is skipped. Evidence: goldens `key_event_test`, `KeyEventOrder`.
2. **Flash 11+ has a hidden clip that inherits `MovieClip.prototype`.** s28 modelled its `onLoad` call only, as a string receiver. It is one more
   MovieClip (`typeof` is `movieclip`, it prints as `_global`) and also gets the mouse events and key events. It takes its turn by age: after clips
   that scripts created, before clips the first frame placed. `action.c` `g_hidden_clip`, `hiddenClipDispatch`; the s28
   `rootOnLoadProtoPseudoReceiver` is gone. Evidence: golden `PrototypeEventListeners` (`onMouseDown`, `onKeyUp`), FP32 capture
   `SWFRecomp-CC-history:SWFRecompDocs/plans/session28-fanout-reports/w1-local-oracles/w2-root-onload-proto/v4_this_probe` (what it is), and
   `regression/avm1_root_onload_proto`. **By symmetry only, not recorded:** `onMouseUp`, `onMouseMove`, `onKeyDown`.
3. **A dragged object moves.** In the two test modes `startDrag` set the drop target but never moved the clip. `action.c` `dragMoveBegin` /
   `dragMoveUpdate` follow Ruffle's `Player::update_drag`: lock-centre, offset, constraint rectangle in the parent's space. The browser build
   does not move a dragged clip either; I left it alone because I cannot run it here (see leads). Evidence: golden `DragDropTest`.
4. **A script that changes `TextField.scroll` gets one `onScroller`**, after the frame's scripts and before the tick's input, however many times it
   changed the value. `action.c` `tfQueueOnScroller`. The mouse wheel still fires at once. Ruffle fires none. Evidence: golden `edittext_onscroller`.
   **One golden behind it**; other sources of a scroll change (`maxscroll`, text) are not modelled.
5. **A child of a button's old state stays reachable only while it has an unload handler to run.** Without one it is gone at once.
   `actionFireOnUnload` now returns whether it queued a handler; `ng_update_button_states_in_dl` uses that. Evidence: goldens `ButtonEventsTest`,
   `ButtonPropertiesTest`.
6. **The `onUnload` handler of a clip the timeline removed runs to its end, on the clip that defined it.** Ours ran on whatever clip was current, and the
   "base clip is removed" halt stopped it after its first call. `action.c` `enterUnloadHandlerBaseClip`, `g_unloading_clip`. Evidence: golden
   `ButtonEventsTest` (a bare `getDepth()` in the handler); `regression/avm1_onunload_setvar_scope` still passes.
7. **A button state without records shows nothing.** The recompiler copied UP into an empty OVER, and OVER into an empty DOWN. That kept the UP
   children alive over a roll-over. `SWFRecomp/src/swf.cpp`, `tagDefineButton` state functions. The clip pick in `action.c`
   `mc_get_pixel_aabb_ng` now uses a button's HIT state in every state; it used the children on show, so an empty OVER state could not be pressed.
   Evidence: golden `ButtonPropertiesTest` (the SWF has no OVER record). I parsed every SWF of the downloaded suites: 8 tests have an AVM1 button with
   an empty OVER or DOWN state beside a filled one: `ButtonPropertiesTest`, `KeyEventOrder`, `attachExtImported`, `attachImported`,
   `attachMovieTest`, `duplicate_movie_clip_test`, `replace_buttons1test`, `regression/avm1_button_textfield_path_binding`. All 8 are in the gate.
8. **AVM2 `dropTarget` is the frontmost display object of any kind**, a `Shape` included. Ours used the mouse pick, which only finds interactive
   objects. `avm2_display.c` `topmost_object_under_point`. Evidence: golden `sprite_dropTarget`.

## What is left on each open row

- **`ButtonEventsTest`, golden fix wanted** (`fixes.json` is the coordinator's). The 3 lines are `PASSED:  == ` where the golden has lost its final blank. It is the
  class already in `fixes.json` as "upstream golden had trailing spaces stripped". `misc-ming.all/VarAndCharClashTest/output.txt` line 6 keeps the
  blank for the same check code. An FP32 capture cannot reach these lines, because the oracle has no mouse. With the three blanks restored the row passes.
- **`ButtonPropertiesTest`**: 10 lines are the same lost blank as above. The eleventh is a last `PASSED: instance12 == instance12`, printed by a roll-out that
  `input.json` does not contain. The recording had one more mouse move than the file. Completion: add that move upstream. The blanks need the same golden fix.
- **`KeyEventOrder`**: `o2` is missing at the first key press. The test defines `o2` in frame 3 and the first key of `input.json` comes on tick 2.
  No event order can print it; Ruffle lacks it for the same reason. Completion: a `Wait` upstream.
- **`avm2/sprite_dropTarget`**: ours prints the 2 `TypeError: Error #1009` lines, as Ruffle does. The recording has none. I did not find a rule that would drop
  them: an uncaught error in a handler is printed in other goldens. The likely cause is the player of the recording. Unverified.
- **`DefineTextTest`**: (a) a clip with a text child is picked on its box; Flash picks on the glyphs, and the middle of an "O" is a hole, so we count 15
  clicks and Flash 2. (b) The last 5 clicks need a frame advance that `input.json` has no `Wait` for, so (a) alone does not flip the row.
- **`movieclip_library_state_values`**: the test has no `input.json`. `_xmouse = 21` is where the recording's mouse was, at x = 21 and y = 0 (`_ymouse` agrees with
  ours). `_url` is the path on the recording host. Nothing else differs, so there is nothing to price.

## Results

### Headline rows, clean `origin/master` against the patch, same machine

Graphics and no-graphics gave the same status on every row, before and after.

| row | before | after |
|---|---|---|
| `misc-ming.all/key_event_test` | ruffle_matched | **pass** |
| `misc-ming.all/PrototypeEventListeners` | ruffle_matched | **pass** |
| `misc-ming.all/PrototypeEventListeners__fp10` | pass | **fail (priced)** |
| `misc-ming.all/DragDropTest` | ruffle_matched | **pass** |
| `avm1/edittext_onscroller` | ruffle_matched | **pass** |
| `misc-ming.all/ButtonEventsTest` | ruffle_matched (13 lines) | ruffle_matched (3 lines, blanks only) |
| `misc-ming.all/ButtonPropertiesTest` | ruffle_matched (19 lines) | ruffle_matched (10 lines blanks only, 1 missing line) |
| `misc-ming.all/KeyEventOrder` | ruffle_matched (20 lines) | ruffle_matched (2 lines) |
| `avm2/sprite_dropTarget` | ruffle_matched (15 lines) | ruffle_matched (2 lines) |
| `misc-ming.all/DefineTextTest` | ruffle_matched (4 lines) | unchanged |
| `avm1/movieclip_library_state_values` | ruffle_matched (2 lines) | unchanged |

### Gate

| set | runs | result |
|---|---|---|
| every misc-ming row, every AVM1 and AVM2 row with an `input.json`, the button, key, drag, focus, hit-area, unload and scroll fixtures of `regression/`, graphics | 289 | 4 flips, 1 priced loss, nothing else |
| the same, no-graphics | 289 | the same 4 flips and 1 priced loss |
| rows outside that set whose SWF names `onUnload`, `onScroller`, `startDrag` or a root `onLoad` handler (`movieclip_destruction_test1-4`, gnash `MovieClip-v5..v8`, `unload*`, `start_drag*`, ...), graphics | 32 | 32 pass |

The reference is the published CI result of each row (status and, in graphics, every image verdict with its outlier count). I ran the clean tree
only for the headline rows and for the graphics rows I had done before switching to this method.
The image failures in the gate, such as `avm1/mouse_events_visible_enabled`, are the same in CI, to the outlier.

### Rebase check

Nine sibling commits landed while I worked. The gate above and the canary ran on `da00181c6`. On the rebased tree I re-ran 135 of those runs: the headline rows
in both modes, and in graphics every `regression/` row of the gate and every row about buttons, keys, text, scrolling, dragging, unloading or attaching.
Same 4 flips, same priced loss, nothing else moved. The other gate rows and the canary were not repeated there.

### Pixels: render canary

The canary list's 129 AVM1 tests, clean `origin/master` against the patch, both with `--recompile`: **177 of 177 images byte-identical**, no trace or image
status change. I left out the 109 AVM2 members: none names `startDrag`, and nothing else in AVM2 changed.

## EXPECTED-FLIP LEDGER

Trace axis, graphics and no-graphics alike:

- rm → pass: `from_gnash/misc-ming.all/key_event_test`, `from_gnash/misc-ming.all/PrototypeEventListeners`,
  `from_gnash/misc-ming.all/DragDropTest`, `avm1/edittext_onscroller`
- pass → fail (priced): `from_gnash/misc-ming.all/PrototypeEventListeners__fp10`
- rm → pass only if the golden fix below is added: `from_gnash/misc-ming.all/ButtonEventsTest`

Pixel axis: no change.

## New unclaimed leads

- **The browser build never moves a clip dragged with `startDrag`.** `swf.c` does not update `g_drag_virt_x/y`, and `dragMoveUpdate` is compiled for the two test
  modes only. Any game with drag and drop shows it. Completion: set the drag point in the `swf.c` mouse-move branch as `input_events.c` does, compile
  `dragMove*` for the browser too, and check in a browser.
- **Glyph-exact and shape-exact picks of button-mode clips.** `mc_get_pixel_aabb_ng` is a box for every clip. `DefineTextTest` shows Flash does not use
  one. Flips nothing in the corpus alone.
- **`onScroller` from other causes** (`maxscroll` or `text` changes, `hscroll`): needs the capture below.
- **Hit state as one shape.** `swf.cpp` keeps the best single HIT record of a button; Flash uses the union of them all.

## LOCAL ORACLE REQUESTS

None of these needs a mouse. All are small AVM1 SWFs for `run_trace.py` in direct mode.

1. Hidden clip: `MovieClip.prototype.onEnterFrame`, `.onKeyDown` and `.onKeyUp` that trace `this`, with one key from `--type`. Does `_global` print for
   `onKeyDown` and `onEnterFrame`, and where in the order? (We do not send it `onEnterFrame`.)
2. `onScroller`: in separate frames, (a) `scroll = 2`, (b) `scroll = 2; scroll = 1`, (c) set to the same value, (d) longer text that raises `maxscroll`, (e) `hscroll = 5`.
   Trace each call and the end of each frame's script.
3. A child removed by the timeline whose `onUnload` calls a bare `getDepth()` and then sets a variable, with the handler defined (a) in the child, (b) on the root.
   It would give rule 6 a fixture without input.
