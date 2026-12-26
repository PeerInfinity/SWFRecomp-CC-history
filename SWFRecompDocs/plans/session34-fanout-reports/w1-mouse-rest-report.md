# s34 w1-mouse-rest: buttons that overlap, `enabled = false`, menus switched off (AVM1)

Final. Base: origin/master `38954d7e`, merged before the last checks.

## Verdicts

| item | verdict |
|---|---|
| 1. `buttons_*` | **DONE**, every line, both modes. A button's methods now follow the same pick as its `on()` actions, so a button on top hides one below it. The "special case" is none: a button without actions or methods hides what is below it like any other. |
| 2. `enabled_*` | **DONE**, every line, both modes. We never asked `enabled` for a method or a clip event. |
| 3. `menus_*` | **DONE**, every line, both modes. The same rule. |
| 4. `enabled` switched during an event (my request, answered) | **DONE**, every line, both modes; a fourth fixture. |
| Live browser path | **DONE and played here.** Linked with emcc 5.0.0 and driven with a real mouse in headless Chromium. All four pages are equal to Flash or differ only in the timing of buttons, see below. |

No row was lost among all 218 rows with an `input.json`, in either mode.

**CI modes: `graphics` and `no-graphics`**, `categories=all`. No recompiler and no AVM2 file is changed. `swf_core.c` and `tag_stubs.c` are untouched, so `no-graphics` is only for the shared mouse code and can wait for the final run.

## New files

`ruffle-tests/tests/swfs/regression/avm1_mouse_buttons`, `avm1_mouse_enabled`, `avm1_mouse_menus_off`, `avm1_mouse_switch`: each `test.swf`, `test.toml`, `input.json`, `output.txt`. The first three are the SWF 8 movies of `pre-launch-oracles/mouse/`; versions 6, 7 and 10 give the same trace, so one version is enough. All goldens are Flash Player 32 captures, unedited.

Beside this report: `w1-mouse-rest/make_probes.py` and `w1-mouse-rest/probes/w1_mouse_switch/`. The patch is a `--binary` diff; it also holds `regression/README.md` (four rows) and one entry in `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`.

## Headline rows, same box

Matching lines of expected lines, and how many lines we print. Both modes give the same numbers.

| row (`regression/`) | clean origin/master | with the patch |
|---|---|---|
| `avm1_mouse_buttons` | 588 / 608, prints 648, fails | 608 / 608, passes |
| `avm1_mouse_enabled` | 252 / 293, prints 463, fails | 293 / 293, passes |
| `avm1_mouse_menus_off` | 465 / 471, prints 728, fails | 471 / 471, passes |
| `avm1_mouse_switch` | 426 / 432, prints 460, fails | 432 / 432, passes |

"Clean" was measured on `0a73f053`; the one commit since (`38954d7e`, curves) does not touch the mouse.

## Expected-flip ledger

- **Trace, both modes:** the four new rows, passing. No other flip.
- **Pixels:** none.

## What Flash does

- **A button hides what is below it**, whether it has `on()` actions, methods or neither.
- **`enabled = false` hides, but hears nothing.** What is below a switched-off clip or button hears nothing either. A parent that is switched off and has no mouse handler does not matter to its children.
- **`enabled` is read once for an event.** The method still follows the clip event or `on()` action that switched the clip off.
- **Switched off while pressed:** no `release`, `releaseOutside` or `dragOut`, and it holds the mouse no longer, so a menu is entered with the button still down. Switched on again after the release, it gets no rollOut.
- **Switched off and on under a mouse that stays, button up:** no new rollOver; rollOut when the mouse leaves.
- **A press on something switched off** counts as a press on nothing: menus are entered from it.

## What changed

| file | change |
|---|---|
| `action.c` | `actionMousePick` returns the button too (`picked_button_clip`, `picked_button_is`); `actionMouseAskEnabled` reads `enabled` once an event into the new field `MovieClip.mouse_off`; `mouse_switched_off` drops what the clip held. An AVM1 movie under AVM2 gets its events without tag.c's pick, so there the buttons with methods are picked in `ng_roll_pick_topmost` |
| `tag.c` | the pick of the buttons remembers the winner's clip (`tagPickedButton`); `clip_mouse_event` and the state machine of the buttons let go of the mouse when switched off |
| `action.h` | the field `mouse_off` |

Who is hit is decided in these shared functions only. When a button acts in the live path is unchanged, for `w1-button-events`. `swf.c` is not touched.

## In the browser

Pages from `build_child_probe.sh`, `input.json` played with a real mouse (a copy of `replay_input.py` for Node), software GPU. Lines of a plain `diff` against Flash:

| row | clean origin/master | with the patch |
|---|---|---|
| `avm1_mouse_buttons` | 10 | 10, all timing |
| `avm1_mouse_enabled` | 140 | 0 |
| `avm1_mouse_menus_off` | 208 | 2, timing |
| `avm1_mouse_switch` | not run | 0 |
| `avm1_mouse_menu` | not run | 0 |
| `avm1_mouse_cover`, `_let_go`, `_order` | not run | 2, 2, 4, all timing |

"Timing" = the same lines, a button's or clip's line one place later or earlier, because a button acts when the frame is drawn. `w1-button-events` item 2 is about that.

Two gaps showed only here and are fixed: the live path does not look the mouse up in every frame, so a clip or button that its own press switched off stayed "inside" or "down". One run of `_enabled` on a loaded box had two `up` lines at a later place; the run on a quiet box is equal.

These pages were built before the merge with `38954d7e`, from the same `action.c` and `tag.c` mouse code. `build_test.sh graphics/three_boxes wasm --graphics` links as well.

## Checks

| check | result |
|---|---|
| all 218 mirrored and regression rows with an `input.json`, and the four new ones, graphics | the same status as in the committed CI results, every row |
| the same, no-graphics | the same |
| pictures of these rows | five comparisons in four rows fail: `mouse_events_visible_enabled` (3,610 px), `stage3d_texture` (4,040), `cache_as_bitmap/edittext_scroll` (287 and 289) with the same counts on clean master here; `away3d_advanced_shallow_water_demo` (3,612) was not run on clean master, but w7-event-order (s33) found it failing there |
| render canary, 4 rows with buttons or a mouse, before and after | 18 pictures, all identical |
| AddressSanitizer (`detect_leaks=0`) on `_buttons`, `_enabled`, `_switch` | clean |
| the four new rows, six older `avm1_mouse_*` rows, `avm1/mouse_events`, `avm1/mouse_events_visible_enabled`, after the merge, both modes | all pass |

The sweeps and the canary ran before the merge. The rest of the canary set and the full suites were not run. Mirrors: upstream Ruffle as downloaded on 2026-12-26.

## Not finished

- **An AVM1 movie under AVM2:** a button without methods hides nothing there, as tag.c's pick does not run for it. Not captured. Completion: let `ng_update_button_states_in_level` run the pick phase before `actionDispatchMC*`, with a capture of `avm1_mouse_buttons` loaded by an AVM2 movie.

## New unclaimed leads

1. **Hand cursor over something switched off** (browser): `ng_update_button_states` reports a hover for it, so the page shows the hand. Ruffle's source gives the arrow (`mouse_cursor`); not checked in Flash.
2. `MovieClip.prototype.enabled = false` is not asked for a clip without properties of its own (`mcIsEnabled`). Not captured.

## LOCAL ORACLE REQUESTS

None. `w1_mouse_switch` was answered (`wave-1-captures/w1-mouse-rest/`).
