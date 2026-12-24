# s31 browser-text-and-pumps: text-field methods and event callbacks now work in the browser

On `master`: `c837f7c86` (browser-only; preprocessed native sources unchanged). Local branch, not pushed:
`local/s31-loadvars-keeps-loop-alive` (native change, one condition; see §4). No CI was dispatched.

## 1. Text-field methods: done

`setTextFormat`, `replaceText` and `replaceSel` (`action.c`, `actionCallMethod`) compiled only in the test builds. The
three gates are deleted. No renderer change was needed: the browser already draws from the state these methods write.

**They are drawn, not only traced.** New fixture `regression/avm1_textfield_scripted_edits_render` (seven fields, one
embedded square glyph, trace and picture from Flash Player 32 on Linux):

| Build | Trace | Picture against Flash |
|---|---|---|
| Browser before | differs | 2,646 pixels differ, largest difference 255 (no colour, size or text change drawn) |
| Browser after | equal | largest difference 33, antialiasing on the glyph edges only |
| Native graphics | equal | passes, largest difference 32 (the tolerance) |

## 2. Event pumps: done

The browser had its own copy of the load drains with timers as the only pump. That copy is gone: the drains and pumps in
`swf.c` `tagMain` now compile in every `swf.c` build. Added to the browser this way: LoadVars, sound-complete, NetStream,
NetConnection, LocalConnection, and the pending root goto after them. So `onData` calling `_root.gotoAndStop(n)` runs
frame n in the same tick (new fixture `regression/avm1_loadvars_root_goto`, Flash golden).

**The 4294967258-wide texture is a fixture defect, not a renderer bug.** The hand-written generators pack the stage
rectangle wrongly, so the header says -38 x 400 pixels. A scan of the mirrored tests found 50 SWFs with a zero or
negative stage size, about 45 of them ours (`regression/*_type1_args`, `*_cross_swf_version` and similar). They draw
nothing in the browser and flood the console, but their traces are valid. Not changed.

## 3. Root-goto rewind cleanup: gate removed, effect not shown

`ng_runPendingRootGoto` (`swf.c`) now calls `actionRewindCleanup` in the browser, as the test builds do. No row I ran
tells the two apart: for method gotos the same cleanup has already run in `ng_executeGotoTagsOnly`.

## 4. Found by our own test: a LoadVars load pending at the end of the movie is lost

In every build, the frame loop exits when the movie has ended and nothing is alive, and a pending LoadVars load did not
count. A load started by the last frame after the tick's pump never delivered `onData`; Flash delivers it.

- Browser: fixed on `master` (`swf.c`, the browser arm of `events_drained`).
- Native: the local branch adds the load to `actionHasPendingLoadInits` (`action.c`), which both loops already test and
  which already counts LocalConnection messages, and removes the browser arm. Fixture
  `regression/avm1_loadvars_root_goto_last_frame` (Flash golden) is on the branch: it fails on `master` natively.
- Branch commit `6f5746cb6`. Passing in both native modes on the branch: the new fixture, `avm1_loadvars_ondata_overflow`,
  `LoadVars-v7`, `loadvariables`. The failure without it was seen in no-graphics only. It needs a graded run in both modes.

## Browser rows

| Rows | Before | After |
|---|---|---|
| `textfield_set_text_format_args`, `edittext_set_text_same`, `selection`, `edittext_set_text_same_after_edits`, `textfield_set_text_format_text_change` | all differ | equal |
| `lv_ondata_type1_args`, `lc_onstatus_type1_args`, `lc_method_type1_args` | stop after line 1 | equal (then GPU errors, §2) |
| `sound_load_start`, `netstream_play_flv` | stop after line 3 / 2 | equal |
| `netconnection_serialize_arrays` | stops after line 1 (built without the fetch log) | equal (built with it, `-DLOG_FETCH=1`) |
| `netstream_seek_flv`, `loadvariables`, `avm1_browser_gated_textfield`, `avm1_child_timeline_advance`, `avm1_set_new_text_format_instance`, `avm1_enterframe_root_goto_opcode`, `avm1_timer_root_goto_stopped_{gs,nf}`, both `avm1_loadvars_root_goto*` | not run | equal |
| `LoadVars-v8` | not run | equal apart from one Chrome GPU warning in the console |

Also equal after the change (not run before): `localconnection` (406 lines), `sound_load_multiple_instances`.

Not clean, with the reason:
- `TextField-v8`: `restrict = ""` reads back null where the Flash golden has `""`. Not a browser gap: `action.c` does this
  in every build, to match Ruffle's `edittext_restrict`. Worth a Flash check under Flash-over-Ruffle.
- `avm1_edittext_restrict_onchanged` needs scripted typing, which the probe page does not send.
- `lv_cross_swf_version`: its trace lines equal the golden once the GPU errors from the bad stage size are filtered out.

## Native proof

Preprocessed `swf.c`, `swf_core.c` and `action.c`, no-graphics, graphics, and graphics with
`MAX_FRAMES`/`SWF_BYTES_LOADED`: same md5 as `06a6f0c45`. `tag.c` was not touched.

**The check in earlier sessions was partly empty:** without `constants.h` on the include path `gcc -E` stops at the first
missing header, so `swf_core.c` hashed as an empty file (and `action.c` would have hashed as its first few lines). Look at
the stderr, not only the hash. Needed: the test's `RecompiledTags`, `third_party/libtess2`, `lib/zlib`.

## Smokes (final build, SwiftShader Chrome)

- Doodle Jump: 4 of 4 runs reach frame 1 at tick 4 and keep ticking, as before.
- N, which itself calls `setTextFormat`: 984 lines identical to the reference trace; the level screen draws normally.
- Formatted text: the fixture in §1.

The code was smoke-tested on `4335a51eb` plus this change. After rebasing onto `06a6f0c45` one page was rebuilt
and run: `avm1_textfield_scripted_edits_render`, trace equal.

## Functions touched

`action.c`: `actionCallMethod` (branch also `actionHasPendingLoadInits`). `swf.c`: `ng_runPendingRootGoto`, `tagMain`.

## Expected ledger

Two new rows on `master`, both expected to pass in both modes: `avm1_textfield_scripted_edits_render`,
`avm1_loadvars_root_goto`. With the branch, one more: `avm1_loadvars_root_goto_last_frame`. No other row should move
from `master`; the branch could move a row whose last frame starts a load.

## Next

1. Loaded-movie group: `avm1_loaded_shell_consumers_seq`, `avm1_loaded_shell_root_lookup`, `avm1_mcl_load_tick`.
2. `call("/mc:frame")` runs in the root (`actionCall`, two gates, row `call`).
3. `string_paths_variable_scopes`: find why it prints nothing in the browser.
4. Small: repack the stage rectangle in the ~45 fixture generators.
