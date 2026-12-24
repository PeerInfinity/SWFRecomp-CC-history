# s31 w1-avm2-lifecycle: SWF ≤ 9 gotos, loaded images, signed `.swz`, and seven AVM2 `ruffle_matched` rules

**NEW files:** only this report and `w1-avm2-lifecycle.patch`. No new source file and no new fixture.
Base `origin/master` `f5e4b8a4`. Upstream Ruffle read at `3e5914c74b8000224216487897ad394362b99487`.

**CI needs `categories=full`, graphics** (recompiler emission changed: rules B6 and B7). `avm2/swz` and
`avm2/loader_applicationDomain` now compile about 20 MB of generated Flex C at `-O0`. The first of the two took 62 s here
and the other 15 s from the compiler cache; on separate CI shards both pay the 62 s.

## Verdicts

| # | rule | rows moved | verdict |
|---|---|---|---|
| A1 | SWF ≤ 9: a goto in the Construct phase queues its clip; its children are constructed after the walk | 4 × `avm2/swf_9_goto_in_*` rm → pass | GO |
| A2 | the script-cleanup queue survives a nested goto (Ruffle ec0cb89c2) | `timeline/frame_script_cleanup_replace_then_goto` mismatch → pass | GO |
| A3 | a loaded image is its own `root`, with the Loader's `contentLoaderInfo` | `avm2/loader_image_root` mismatch → pass | GO |
| A4 | `Loader.loadBytes` unwraps a signed `.swz` and runs its SWF | `avm2/swz`, `avm2/loader_applicationDomain` mismatch → pass (with A5) | GO; it priced at M |
| A5 | `loadBytes` called from an `init`/`complete` handler boots its child in the same tick | needed by A4 | GO |
| B1 | E4X mutations send every `setNotification` command | `from_avmplus/e4x/XML/setNotification` rm → pass | GO |
| B2 | Array methods read an overridden `length` getter | `from_avmplus/as3/Array/bug_535446` rm → pass | GO |
| B3 | one nested frame per MovieClip in a SimpleButton's up state | `avm2/simplebutton_childevents_multichild`, `timeline/frame_script_button_order` rm → pass | GO |
| B4 | script-set filters read back their own angle; strength past the int range is 0 | `avm2/gradient_values_readback` rm → pass | GO |
| B5 | TextField script edits take the last character's format (text without a line break only) | `avm2/edittext_set_text_same_after_edits` rm → pass | GO |
| B6 | a slot id above the class's trait count is VerifyError #1107 | `avm2/slot_holes_fail` rm → pass | GO |
| B7 | a rejected ABC also reports #1065 for the document class | `avm2/verify_method_info_duplicate` mismatch → pass | GO |

L1′ loader timing was not touched (HELD).

## Results

### Headline rows, clean `origin/master` against the patch, same machine

| row | before | after |
|---|---|---|
| `avm2/swf_9_goto_in_added_handler`, `_added_handler_order`, `_added_to_stage_handler`, `_frame_constructed_handler` | ruffle_matched | **pass** |
| `avm2/swf_9_goto_in_enter_frame_handler`, `_exit_frame_handler`, `_removed_from_stage_handler` | pass | pass |
| `timeline/frame_script_cleanup_replace_then_goto` | mismatch (1 line) | **pass** |
| `timeline/frame_script_cleanup_register_before_super`, `_remove_readd`, `swf_9_frame_script_goto_later_clip` | pass | pass |
| `avm2/loader_image_root` | mismatch (12 lines) | **pass** |
| `avm2/swz`, `avm2/loader_applicationDomain` | mismatch (no output) | **pass** |
| `avm2/simplebutton_childevents_multichild`, `timeline/frame_script_button_order` | ruffle_matched | **pass** |
| `avm2/gradient_values_readback`, `avm2/edittext_set_text_same_after_edits`, `avm2/slot_holes_fail` | ruffle_matched | **pass** |
| `from_avmplus/e4x/XML/setNotification`, `from_avmplus/as3/Array/bug_535446` | ruffle_matched | **pass** |
| `avm2/verify_method_info_duplicate` | mismatch (1 line) | **pass** |
| `avm2/slot_id_exceeds_trait_count` | ruffle_matched | ruffle_matched (golden edit needed) |

### Gates (graphics; reference = CI graphics run `51429328803`, traces and image verdicts)

| gate | rows | result |
|---|---|---|
| 1: Loader rows, E4X mutation rows, every test that subclasses Array, filter rows, TextField edits, slot and verify rows | 193 | 10 expected flips, 1 loss (`avm2/edittext_set_html_same`, rule B5), fixed and re-run: pass. B5 had also moved 39 pixels of the already failing `from_shumway/acid/acid-textfield` image; after the fix it equals CI again |
| 2: rest of the rm pool, part A rows and siblings, goto/timer/isplaying, button and frame-script rows, 16 `regression/avm2_*` rows, TextField rows again after the B5 fix | 119 | 6 expected flips, 0 losses |
| 3: the goto, frame-script, display and Loader rows first gated with part A alone, repeated on the final tree | 129 | 0 moves, 0 losses (their flips are counted in gate 2) |

Rows run before the B5 fix were not all repeated after it: the fix changes only `spans_script_replace_text`, and every
AVM2 test in the downloaded suites whose SWF names one of its three callers was run again in gate 2 or by itself.

### Pixels: render canary
99 of the canary list's AVM2 tests, clean `origin/master` against the patch: **126 of 126 images byte-identical**, no trace or image status
change. I ran only the AVM2 members; the AVM1 ones do not execute any changed code.

### Landing on the moved master
Siblings landed while I worked, and master is now `0d4c9e00`. `git apply --3way w1-avm2-lifecycle.patch` merges every source
file by itself. The one conflict is `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`: both sides appended at the end,
keep both. On that merged tree I ran 20 rows, all pass: the 16 of the ledger, plus `avm2/gradient_bevel_filter`,
`avm2/bevel_filter`, `avm2/drop_shadow_filter` and `avm2/edittext_set_html_same`. The full gates and the canary above
were run on `f5e4b8a4` only.

### Not run
The categories not downloaded here (`avm1`, `from_gnash`, `text`, `swf`, `audio`, `import_assets`, `stage3d`), full suites, no-graphics mode, ASAN, and the AVM1 canary members: the patch touches only `src/avm2/`, the ABC parser and
emitter, and the test runner.

## EXPECTED-FLIP LEDGER

**Trace, `ruffle_matched` → `pass` (11):** `avm2/swf_9_goto_in_added_handler`, `avm2/swf_9_goto_in_added_handler_order`,
`avm2/swf_9_goto_in_added_to_stage_handler`, `avm2/swf_9_goto_in_frame_constructed_handler`,
`avm2/simplebutton_childevents_multichild`, `avm2/gradient_values_readback`, `avm2/edittext_set_text_same_after_edits`,
`avm2/slot_holes_fail`, `timeline/frame_script_button_order`, `from_avmplus/e4x/XML/setNotification`,
`from_avmplus/as3/Array/bug_535446`.

**Trace, `output_mismatch` → `pass` (5):** `timeline/frame_script_cleanup_replace_then_goto`, `avm2/loader_image_root`,
`avm2/swz`, `avm2/loader_applicationDomain`, `avm2/verify_method_info_duplicate`.

**Pixels:** none expected. **Losses:** none expected.


## Rules (mechanism, owner)

All paths are under `SWFModernRuntime/src/avm2/` unless given.

### A1. SWF ≤ 9 goto during the Construct phase
`avm2_display.c`: `swf9_construct_goto_push` (:300, called at the tail of `run_goto`, :3228) and
`swf9_construct_goto_drain` (:332, called by `avm2_display_run_tick` after the Construct walk and before
`frameConstructed`). It applies only while `frame_phase == PHASE_CONSTRUCT` and the clip is initialized. The clip is
skipped by `construct_frame_obj` while queued. A goto from a `frameConstructed` handler is not queued: it only arms the
clip's pending script. The s30 rules R1 and R2 are unchanged. The queue is a GC root.
Limits, unverified in Flash: a goto inside a constructor keeps the old path, and a clip sent twice keeps its first place.

### A2. Script cleanup after a nested goto
`avm2_display.c` `avm2_display_inner_goto_frame` (:2919): queued clips get `last_queued_script_frame = -1` before the
queue is emptied, so their scripts are queued again. `mc_goto_frame` pushes a queued goto only for SWF ≤ 9.

### A3. Loaded image root
`avm2_display.c` `loader_deliver` marks the image Bitmap as a root and gives it the Loader's LoaderInfo.
`is_loaded_image_root` (:1322) keeps it out of the `hitTestPoint` root search and of the two default
PerspectiveProjection sites, whose behaviour for an image is unverified.

### A4. Signed `.swz`
`avm2_display.c` `der_next`, `swz_unwrap` (:7264), called by `loader_load_bytes`. `ruffle-tests/verify_output.py`
`swz_payload` (:1603) extracts the same SWF for the recompiler and builds its C at `-O0` (45 s against 187 s at `-O2`).
The signature and certificate dates are not checked. `Loader.load()` of a `.swz` URL is not covered.

### A5. `loadBytes` from a load handler
`avm2_display.c` `avm2_loader_run_exit_frame`: a second pass boots loads that a handler started in this flush
(`boot_this_flush`). Loads started anywhere else keep their tick.

### B1. `XML.setNotification`
`avm2_xml.c` `xml_notify_{added,changed,text,removed}` (:430 on), called from every E4X mutation path. The argument is
coerced to Function (#1034). The golden prints only command names, so the `value` and `detail` arguments of the node, text and
namespace commands are unverified. Trees without a notifier pay one parent walk per edit.

### B2. Overridden Array `length`
`avm2_array.c` `array_visible_length` (:49), used by `join`, `concat` and `splice`. A plain Array takes the old path.

### B3. SimpleButton nested frames
`avm2_display.c` `button_construct_states` (:14199) and `mc_add_frame_script` (:8822), new trailing field
`nested_script_pass`. (a) One nested frame runs per MovieClip in the up state. (b) A clip made with `new` in a frame
script, whose `super()` ran such a nested frame, does not run a script it then registers for its current frame. The same
case during the Construct phase is left as it was: no capture covers it.

### B4. Filter readback
`avm2_filters.c` `readback_angle` (:257). Only a filter placed by the SWF reads back Fixed16 radians.

### B5. TextField script edits
`avm2_text.c` `spans_script_replace_text` (:1133), behind `appendText`, `replaceText` and `replaceSelectedText`. The
format used becomes the default format. For a field that is not on the stage the selection counts as a caret.
Style-sheet fields and typed input are unchanged. **Text that contains a line break is excluded** and behaves as on master:
two goldens contradict the rule there. In `from_shumway/acid/acid-textfield` Flash paints a "." appended after the last
`</p>` in the original red, not in the last character's colour, and `avm2/edittext_set_html_same` keeps its default format.
My first version had no such guard and lost both; the gate caught it. Unverified: insertion between two formats, and
the on-stage selection.

### B6. Slot ids
`SWFRecomp/src/abc/abc_parser.cpp` `checkInstanceSlotIds` (:580). It checks classes whose ancestors are all in the same
ABC, or `Object`. An audit of 3917 ABC blocks in the corpus, `SWFRecomp/tests` and `docs` found three violating tests: the two slot
rows and `avm2/slots_force_autoassigned`, which extends a player class, is exempt and still passes.

### B7. #1065 after a rejected ABC
`avm2_ops.c` `avm2_abc_load_error_body`, printed by `avm2_display_build_stage`. Two of three Flash captures of a rejected
ABC print it (`verify_method_info_duplicate`, `slot_id_exceeds_trait_count`); `verify_method_info_oob` (#1027) does not,
so #1027 is excepted. Why it differs is unknown.

## Part B pool: every AVM2-VM `ruffle_matched` row, re-run on the patched tree and re-priced

51 rows. 11 now pass, 40 stay `ruffle_matched`, and none moved the other way.

| group | rows | price and how to finish it |
|---|---|---|
| **now pass** | 4 × `avm2/swf_9_goto_in_*`, `simplebutton_childevents_multichild`, `gradient_values_readback`, `edittext_set_text_same_after_edits`, `slot_holes_fail`, `from_avmplus/e4x/XML/setNotification`, `from_avmplus/as3/Array/bug_535446`, `timeline/frame_script_button_order` | done |
| golden edit only | `avm2/slot_id_exceeds_trait_count` | coordinator request 1 |
| loader timing | `avm2/loader_events_2`, `from_shumway/as3-loader/LoaderTest` | L1′, HELD |
| lifecycle | `simplebutton_childevents_script_order` (one moved line), `mixed_avm/avm2_loads_avm1_events`, `from_shumway/getobjectsunderpoint` | M each; the first needs its mechanism found |
| AVM2 core, small | `from_avmplus/as3/Array/length_mods` (S–M: AS3 methods found on `Array.prototype`), `from_avmplus/regress/bug_539328` (S–M: private namespace in describeType; qualified names belong to w1-avm2-classes) | not funded |
| AVM2 core, medium | `avm2/number_convert_errors` (M: emission by static type), `avm2/amf0_date_xml_reference` (AMF0 reference table; w1-avm1-amf0 owns the core) | not funded |
| AVM2 core, large | `coerce_to_primitive_side_effects_with_nulls` (typed nulls), `primitive_bound_methods` (bound-method identity), `dictionary_weak_keys` (GC timing), `from_shumway/avm1movie` | L |
| text engine | `textblock_line_changes` (44 lines), `textblock_recreateline` (34 lines) | M: TextLine reset on recreate |
| classic text | `edittext_tab_stops` (6 lines: 358.25 against 286.65, 393.05 against 388.3), `from_shumway/acid/acid-textfield` (text runs) | S–M, M |
| needs a probe | `avm2/bounds_mode`, `from_shumway/acid/acid-text-x`, `from_shumway/acid/acid-shapes-testing` | S to M once probed |
| other owners | `bitmapdata_generatefilterrect_offset_up` (w1-bitmap-filters), `blend_transform` (render) | — |
| debug player or untestable | `coerce_property` (heap address), `error_1034_debug_string`, `sprite_dropTarget` (input-driven) | NO-GO |
| platform (soft NO-GO) | `edittext_device_transform_{layout,metrics,negative}`, `fonts/device_font_no_ink`, `from_shumway/flash_text_TextField`, `_TextField2`, `flash_net_SharedObject`, `as3-loader/events/loader-events`, `soundchannel_position`, `soundchannel_soundcomplete`, `uncaught_errors_stringified`, `from_avmplus/as3/Types/Number/cos` | unchanged since s30 |
| declined | `array_sort_swf10_64bit` (host bitness) | NO-GO |
| Flash crash | `displayobjectcontainer_stopallmovieclips_nonconstructed` | never replicate |

`loader_events_2` and `mixed_avm/avm2_loads_avm1_events` were not re-diffed line by line; their prices are carried from s30.


## Documents changed
- `ruffle-tests/tests/swfs/avm2/ignored_tests.txt`: removed `swz`, `loader_applicationDomain`,
  `verify_method_info_duplicate`, `simplebutton_childevents_multichild`, `slot_holes_fail` and
  `swf_9_goto_in_construct_frame` (passing since s30).
- `ruffle-tests/policy/ACCEPTED_DIFFS.md`: Category 13 and the `verify_method_info_duplicate` row marked resolved.
- `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`: one s31 entry at the end.

## Coordinator requests
1. `avm2/slot_id_exceeds_trait_count`: we now print both Flash errors, but the `flash_fixes` golden is the raw projector log with
   a blank line after each error. Every other golden omits that line. Drop the one between the two errors and the row
   goes `ruffle_matched` → `pass`. Then prune it from `ignored_tests.txt`.
2. `fixes.json`: the "reason" texts of both slot rows say we do not implement the check. That is no longer true.
   Re-run `scripts/generate_upstream_reports.py` after the edit.
3. `NO_GO_REGISTER.md` items on `swz` / `loader_applicationDomain` ("runtime-loaded `.swz` ABC", about :155 and :207)
   are out of date.

## New unclaimed leads
- `from_avmplus/as3/Array/length_mods`: `Array.prototype.X` resolves to the bound AS3 method, because the AS3 namespace
  is folded into public. S–M; it touches the inline cache.
- `avm2/number_convert_errors`: the stack frame follows the static type of `int(x)`/`uint(x)`. M, recompiler emission, +1.
- `Loader.load()` of a `.swz` URL could reuse `swz_unwrap`. No corpus row needs it.
- `avm2/simplebutton_childevents_script_order`: the first nested pass runs Down, Main, Up, Over in Flash, later ones
  Main, Up, Down, Over. The mechanism is unknown.

## LOCAL ORACLE REQUESTS
None blocks landing. Each would confirm a limit stated above.
1. SWF 9: `gotoAndStop` inside a constructor, and two gotos on one clip in one `added` handler: order of the children's constructors.
2. `XML.setNotification`: print `value` and `detail` for `nodeAdded`, `nodeChanged`, `nodeRemoved`, `textSet`, `namespaceSet`.
3. A loaded image: `hitTestPoint` on it, and `root.transform.perspectiveProjection`.
4. `TextField`: `replaceSelectedText` with a selection, on and off the stage; `replaceText` between two formats; `appendText` after a link;
   `appendText` and `defaultTextFormat` when the text has several paragraphs.
5. A clip constructed by the timeline whose `super()` builds a SimpleButton, then `addFrameScript(0, f)`: does `f` run?
6. Filters: `strength` 200 and 300 set by script, then read back.
7. An ABC that fails with #1027 and has a document class: does #1065 follow?
