# w7-field-variables, SECOND DELIVERY: text fields that get their text through a variable

Status: final, on `origin/master` `a9af2899`, which holds the first delivery. `w7-field-variables.patch` is the second delivery only.

## What is new in the second delivery

- **A clip that comes after its field takes it, as in Flash,** in the same frame or a later one. Flash looks for that clip **from the root**, also when the path is relative and the field is inside another clip: `c.v` leads to `_root.c`, not to the clip `c` beside the field. A field that was bound before finds its own clip again when it is put back. One rule explains all five captures (`tfWaitingClip`, `action.c`).
- **The first delivery broke some of these cases.** Master before it (`e9ecbed1`) passed `_late` and `_made`; `a9af2899` fails both. This patch repairs them.
- **New fixtures**, text only, Flash's traces: `avm1_field_variable_late` (8 lines), `avm1_field_variable_made` (25), `avm1_field_variable_nested` (4), `avm1_field_variable_deep` (4).
- **Ledger addition:** `regression/avm1_field_variable_late`, `_made`, `_nested`, `_deep`: new, trace pass, no picture. No other row is expected to change.
- New files: `ruffle-tests/tests/swfs/regression/avm1_field_variable_late/`, `avm1_field_variable_made/`, `avm1_field_variable_nested/`, `avm1_field_variable_deep/` (`test.swf`, `test.toml`, `output.txt` each).

Changed outside the patch, take them from the branch: `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (the entry on variables of AVM1 text fields) and `ruffle-tests/tests/swfs/regression/README.md` (two rows).

### Before and after

Clean `a9af2899` against the patch, same machine, `--mode=graphics`:

| Test | Master | Patch |
|---|---|---|
| `avm1_field_variable_late` | fail, 1 of 8 lines | pass |
| `avm1_field_variable_made` | fail, 16 of 25 lines | pass |
| `avm1_field_variable_nested` | fail, 3 of 4 lines | pass |
| `avm1_field_variable_deep` | fail, 3 of 4 lines | pass |
| the five fixtures of the first delivery | pass, 0 px | pass, 0 px |
| `avm1_edittext_path_variable_scope`, `_same_frame`, `avm1/textfield_variable`, `DefineEditTextVariableNameTest` | pass | pass |

- **32 other rows, none changed**, trace and px count alike: the avm1, Shumway, Gnash and `visual/text` rows with bound fields that I ran for the first delivery, `loadVariables`, loaded movies, `TextField`, `MovieClip`.
- **No-graphics mode:** all nine fixtures pass.
- **Browser** (emsdk 5.0.0, function only): it links without warnings, `root` and `clip` are at 0 px, and the traces of `_deep` and `_made` equal Flash's.
- **Render canary:** not run. The patch changes only which clip a waiting field is bound to.

# First delivery (landed as `b21b3133`; its numbers are from that time)

Branch `fanout/w7-field-variables`, on `origin/master` `e9ecbed1`.

## Verdicts

1. **Fields bound to a variable: LANDED.** A field shows its variable whoever writes it, and only its own. The wave-6 movie `clip` goes from 636 wrong px to 0. Five new fixtures (131 lines of Flash's trace, five pictures) are exact.
2. **The root in the browser: LANDED, same cause.** The browser draws both fields of `root` and of `clip` now; before, each movie lacked one.
3. **Fields without "use outlines": NO-GO, priced.** Flash draws them with the machine's font while `embedFonts` is false. No graded picture has such a field, and the trace rows pass because our embedded glyphs stand in for that font.

## New files

- `ruffle-tests/tests/swfs/regression/_lib/field_variable.py` (generator)
- `ruffle-tests/tests/swfs/regression/avm1_field_variable_v6/`, `avm1_field_variable_v8/`, `avm1_field_variable_loaded/`, `avm1_field_variable_values_v6/`, `avm1_field_variable_values_v8/`: each `test.swf`, `test.toml`, `output.txt`, `output.expected.png`; `_loaded` also has `child.swf`
- `w7-field-variables.patch`, `w7-field-variables/requests2/`, `w7-field-variables/requests3/` beside this report

Changed outside the patch: `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at the end). `ruffle-tests/tests/swfs/regression/README.md` has two new rows and is not in the patch either: take both files from the branch.

## 1 and 2: what was wrong, and the rule

A frame's script runs after the frame's tags. So "set in the frame that places the field" and "set before the field is placed on the root" both mean: the variable is written when the field is already there. The write has to reach the field.

- `x = ...` and `var x` in a clip's own script stored the value and told no field. This is `clip`.
- On the root, the code that told the fields was compiled for `NO_GRAPHICS || OFFSCREEN_RENDER` only, so not for the browser. This is `root`.
- That code went by the name alone: writing `v` anywhere changed every field in every clip whose variable is called `v`.

Now every write ends in one function, `tfVariableWritten` (`action.c`), in all builds: SetVariable, DefineLocal, SetMember, `with`, `loadVariables`, init objects, a field's own `text`, `addProperty`. It tells the fields bound to that variable of that clip. The name scan and its cache are gone.

| Case (FP32) | Result in Flash, and in ours now |
|---|---|
| set by the clip's script before, with or after the field; twice; by `var`; by `this.v = ...` as a member | shown |
| set by the parent (`clip.v`, `clip:v`), `tellTarget`, `with`, a function of the clip | shown |
| field's variable is a path: `_parent.v`, `_root.v`, `/:v`, `/clip:v`, `_root.clip.v` | shown |
| field removed and placed again; variable changed meanwhile | the variable's value now |
| the tag has a text and the variable has a value | the variable wins |
| the tag has a text and the variable has none | the variable gets the text |
| `duplicateMovieClip`, `attachMovie`, init object | shown |
| the same in a loaded movie, and set from outside it | shown |
| `undefined` written | empty in SWF 6, "undefined" from SWF 7 |
| `delete` | the text stays |
| `addProperty` on the variable | as if `undefined` were written; the getter is not asked |
| the field's clip goes away and is placed again | bound again (`avm1/textfield_variable`) |
| never bound; the timeline places or a script makes the clip after the field, in the same frame or later | bound, if the path leads there from the root (`avm1_field_variable_late`, `_made`, `_nested`, `_deep`, `DefineEditTextVariableNameTest`) |

Also fixed on the way: `tellTarget("")` in a script of a loaded movie's own timeline went back to `_root` instead of the loaded movie (`action_queue.c`, `aq_dispatch_script`). This merged with `w2-enterframe-goto`'s change in the same function.

## Before and after

Clean `origin/master` `e9ecbed1` against the patch, same machine, `--mode=graphics`; px are outliers at tolerance 0.

| Test | Master: trace, picture | Patch: trace, picture |
|---|---|---|
| `avm1_field_variable_v6` | fail, 6627 px | pass, 0 px |
| `avm1_field_variable_v8` | fail, 6651 px | pass, 0 px |
| `avm1_field_variable_loaded` | fail, 4101 px | pass, 0 px |
| `avm1_field_variable_values_v6` | fail, 1983 px | pass, 0 px |
| `avm1_field_variable_values_v8` | fail, 2055 px | pass, 0 px |
| `field_variable/clip` (wave 6) | pass, 636 px | pass, 0 px |
| `field_variable/root` (wave 6) | pass, 0 px | pass, 0 px |
| `avm1/textfield_variable`, `DefineEditTextVariableNameTest`, `avm1_edittext_path_variable_scope`, `_same_frame` | pass | pass |

The five fixtures also pass in no-graphics mode, where master fails all five.

**Browser** (emsdk 5.0.0, `child_probe` build, SwiftShader; function only). Px that differ from Flash's picture, any level:

| Movie | Master | Patch |
|---|---|---|
| `root` | 212 (one of the two fields missing) | 0 |
| `clip` | 212 (one of the two fields missing) | 0 |

- The browser traces of `_v8`, `_loaded` and `_values_v6` equal Flash's (built before the merge of `e9ecbed1`).
- The `child_probe` link has no linker warnings (`--fatal-warnings`), also after the last merge. `build_test.sh graphics/three_boxes wasm` was not run: it needs `swfmill`.

## Regressions and canary

Run on master `874af067` against the patch merged with it; after the merge of `e9ecbed1` only the rows of the first table were run again.

- **101 rows besides the fixtures, none changed**, trace, status and px count alike: fields bound to variables (avm1, Shumway, Gnash, `visual/text`), `loadVariables`, `tellTarget`, scopes, loaded movies, `TextField`, `TextFormat`, `MovieClip`, and 5 of the 16 rows with fields without outlines.
- **Canary:** I ran the 30 members that have an AVM1 text field, not all 534. The pictures kept from these rows and the others (44) are byte-identical.
- Not run: most Gnash rows. 355 Gnash movies have a bound field, mostly the `_trace_text` window of the test library; I ran 20. CI grades the rest.
- `avm1_root_place_after_loaded_movie` fails before and after, with the same output.

## EXPECTED-FLIP LEDGER

| Row | Trace | Picture |
|---|---|---|
| `regression/avm1_field_variable_v6`, `_v8`, `_loaded`, `_values_v6`, `_values_v8` | new, pass | new, pass at 0 |
| every other row | no change expected | no change expected |

A Gnash row that changes would point to a write that the old name scan carried by accident.

## 3: fields without "use outlines"

**What Flash does** (`avm1_field_outlines`, FP32): the value of `embedFonts` at the moment decides.

| Field | `embedFonts` | Width x height of "lilil" |
|---|---|---|
| outlines | true | 30 x 12, embedded |
| no outlines | false | 15 x 15, the machine's font |
| outlines, then a script sets false | false | 15 x 15, the machine's font |
| no outlines, then a script sets true | true | 30 x 12, embedded |

The same holds for a field that gets its text through a variable.

**Who decides in ours:** the recompiler passes the flag on, and `embedFonts` reads right. The renderer takes the embedded glyphs whenever the font has any, whatever `embedFonts` says. The movie is 1869 px off.

**Price:** the graded corpus has 16 such movies whose font has glyphs, all in `avm1`. None compares a picture, and none has a `[fonts.*]` section.

- 15 pass their trace today: the embedded glyphs give the widths of the installed font of the same name.
- `movieclip_hittest_shapeflag` fails 4 lines, which are already accepted as device-font lines.
- So no row can be gained, and 15 can be lost. None of the 16 can be judged without the font its author had installed.

**Completion:** a real device face for AVM1 fields (as the builds with a `[fonts.*]` section have), then choose the face by the live `embedFonts`. **Reopen** when a graded picture has such a field, or a game shows the visible fault: letters missing from an embedded subset are not drawn by us, and Flash draws them.

`avm1_field_outlines` is no fixture, because its picture depends on the machine's fonts.

## Fixtures against the captures

Two clips of `_values_*` were called `number` and `object` in the captured movie, and `_v6`, `_v8` and `_loaded` had two more cases (`path`, `slash`). The names and cases were changed after the capture, and the golden lines with them; the pictures are the captured ones. Both changes hide faults that have nothing to do with fields; they are the first two leads.

## New unclaimed leads

1. **SetVariable with the name `this.v` or `:v` sets nothing in Flash** (SWF 6 and 8, a clip's own script). Ours sets `v`. Captures: lines `path` and `slash`.
2. **In SWF 6, a clip called `number` or `object` is not found by ours**: the lookup ignores case and meets the global `Number` or `Object` first. Flash finds the clip.
3. The device face for AVM1 fields (section 3).

## LOCAL ORACLE REQUESTS

none
