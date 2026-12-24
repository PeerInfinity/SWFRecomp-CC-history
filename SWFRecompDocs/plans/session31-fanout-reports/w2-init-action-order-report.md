# w2-init-action-order: when init actions run, and the rewind's short-lived clips

New files on the branch (none in the patch; it adds no source file and no fixture):

- `SWFRecompDocs/plans/session31-fanout-reports/w2-init-action-order-report.md`, `w2-init-action-order.patch`
- `SWFRecompDocs/plans/session31-fanout-reports/w2-init-action-order-oracle/build.py`. It writes the 10 oracle SWFs next to itself; they are not committed, because `.gitignore`
  excludes them there

Also on the branch but outside the patch: one entry appended to `ruffle-tests/policy/FLASH_BUGS_REPLICATED.md`. Take it with the patch.

Base: `origin/master` `5e78b6b3`, merged into the branch (it holds the lazy native members change, `a6c2271e`). The patch is against that commit. Most of the
measuring was done on `dcdf7534`, and the init and goto rows were run again after the merge. Ruffle reference: `05ed8059a274860c4016a09e43f0d72356992107`.
**This changes recompiler emission: grade it with `categories=full`, in graphics and no-graphics.**

## Verdicts

| half | verdict | flips |
|---|---|---|
| 1. DoInitAction order | **GO**, with a different rule from the brief's | `InitActionTest`, `action_execution_order_test10`, `registerclass_test3`, `movieclip_destruction_test1`: `ruffle_matched` → `pass` |
| 2. Goto replay (`loop_test10`) | **GO** | `loop_test10`: `ruffle_matched` → `pass` |
| Rules D and E replaced by the shadow slot | **NO-GO, both kept** | each still carries a row the shadow slot does not (below) |

No row lost. No Flash-golden pass was lost in either mode.

## EXPECTED-FLIP LEDGER

Trace, graphics and no-graphics alike, all `ruffle_matched` → `pass`:

- `from_gnash/misc-ming.all/init_action/InitActionTest`
- `from_gnash/misc-swfc.all/action_execution_order_test10`
- `from_gnash/misc-swfc.all/registerclass_test3`
- `from_gnash/misc-swfc.all/movieclip_destruction_test1`
- `from_gnash/misc-ming.all/loop/loop_test10`

Pixels: none expected. Anything else that moves is a regression of this patch or upstream drift.

## Before and after, same box

Master is a separate clean tree of `dcdf7534` with its own recompiler build, at `-O0`. The patch columns are the merged branch at normal optimisation.
On the merged code the five rows are still `ruffle_matched` with all six switches off.

| row | master no-graphics | master graphics | patch no-graphics | patch graphics |
|---|---|---|---|---|
| `init_action/InitActionTest` | ruffle_matched | ruffle_matched | pass | pass |
| `action_execution_order_test10` | ruffle_matched | ruffle_matched | pass | pass |
| `registerclass_test3` | ruffle_matched | ruffle_matched | pass | pass |
| `movieclip_destruction_test1` | ruffle_matched | ruffle_matched | pass | pass |
| `loop/loop_test10` | ruffle_matched | ruffle_matched | pass | pass |
| `avm1/do_init_action_child` (guard) | pass | pass | pass | pass |

Which switch carries which row (`-` = the row still passes with that switch off):

| switch set to 0 | InitActionTest | test10 | registerclass_test3 | destruction_test1 | loop_test10 |
|---|---|---|---|---|---|
| `SWF_INIT_AT_TAG` | lost | lost | lost | lost | - |
| `SWF_PLACED_ONCONSTRUCT` | - | lost | - | - | - |
| `SWF_DUP_REGISTERED_CLASS` | - | - | lost | - | - |
| `SWF_INIT_PROTO_FIRST_READ` | - | lost | - | lost | - |
| `SWF_REWIND_SHADOW` | - | - | - | - | lost |
| `SWF_REWIND_INSTANCE_NUMBER` | - | - | - | - | lost |

The first four are half 1, the last two half 2. With only half 1 on, its four rows pass; with only half 2 on, `loop_test10` passes. To land one half
alone, set the other half's switches to 0 or default them off.

## The A/B

Every row was built once and run twice, patch on and all six switches off, and the **actual output** was compared byte for byte.

- **SWFs with a DoInitAction tag: 151 AVM1 or mixed test directories** out of 2,083 scanned (avm1 78, regression 36, from_gnash 25, from_shumway 4,
  `_rando` 4, visual 3, mixed_avm 1). 146 are in the sweep. The mixed_avm row (`avm2_loads_avm1`) and `mixed_avm/avm1_loads_avm2_doaction` were run
  separately in no-graphics: same output. The 4 `_rando` rows were not run.
- The avm2 and mixed_avm SWFs were scanned too: no avm2 SWF holds one. `from_avmplus` and `stage3d` were not downloaded or scanned.
- **The sweep is 585 entries**: those 146, every movie with ImportAssets, every movie with `registerClass` and a clone opcode, and every multi-frame
  movie with an unnamed or replaced clip.

| set | mode | entries | output changed |
|---|---|---|---|
| sweep | no-graphics | 585 | the 5 ledger rows only |
| sweep | graphics | 585 | the 5 ledger rows only |
| merged code: 146 init rows, goto rows, clone rows | no-graphics | 194 | the 5 ledger rows only |
| merged code: the same rows | graphics | 194 | the 5 ledger rows only |
| merged code: the 3 new `avm1_native_residue_probe` fixtures | no-graphics | 3 | none, all pass |
| rest of the `regression` suite (AVM2-named fixtures left out) | no-graphics | 246 | none (`avm1_hittest_hairline` mismatches with the patch on and off, at `-O0`) |

"Off" stands in for master in the sweep. It was compared with a real master build only for the six rows in the table above, by status. The rest of the
`regression` suite was not run in graphics; the canary covers part of it.

**Graphics canary**: 208 tests, 276 renders, before (clean `dcdf7534`) against after (this patch on `dcdf7534`): 276 md5-identical, 0 differ, no trace or image
status change. It was not repeated after the merge. No member was added: this change moves no pixel in any corpus row.

## Half 1: the rule

**The brief's rule fails two goldens.** It said a sprite's init actions run when the sprite is first instantiated, or at the tag if it is already placed.

- `registerclass_test3`: its first init action already sees a clip that a **later** tag of the same frame places.
- `movieclip_destruction_test1`: `mc3`'s init action sees `mc1` gone, although `mc1`'s Remove tag comes **later** in the frame.

**The rule that fits all four**: a DoInitAction tag puts its script in the action queue, at its own tag position, with the priority of initialize events.
So it runs after all of the frame's tags, in tag order with the initialize events of clips the frame places, and before construct events, class
constructors and frame scripts. The class binding then needs no extra work: constructors already run after that step.

| what | where |
|---|---|
| emission at the tag | `SWFRecomp/src/swf.cpp:4277` (the old prologue call stays for the off switch) |
| queueing and dispatch | `tagDoInitActionAtTag`, `tagRunInitActionIn`, `SWFModernRuntime/src/libswf/tag.c:16920`, `:17017` |
| ImportAssets emitted at its tag | `SWFRecomp/src/swf.cpp:5907` |
| `onConstruct` that an init action assigned to a placed clip | `queue_placed_onconstruct`, `tag.c:13455`; `action.c:45831` |
| class prototype and constructor on a duplicated clip | `cloneRegisteredClassName`, `action.c:45845` |
| first `__proto__` read inside an init action | `initFirstProtoRead`, `action.c:8074` |

Points to know when reviewing:

- **ImportAssets had to move.** The first version lost `avm1/do_init_action_child`: an imported movie's init actions ran before the importer's own,
  because imports were still hoisted. They now run at their tag. This touches the 240 or so gnash `actionscript.all` rows, which all import a helper movie. All
  are in the sweep, in both modes.
- **The duplicate rule also covers the `duplicateMovieClip()` opcode**, not only the method.
- **The `__proto__` rule rests on thin evidence.** Two goldens show the first read giving `Object.prototype`. `registerclass_test3` does not, but it
  differs in two ways (SWF 6, and `MovieClip` named earlier). The code requires both conditions. An oracle request below separates them.
- `onConstruct` runs only when it is the clip's own property. No golden covers an inherited one.

## Half 2: the replay

In `loop_test10` the rewind meets `mc3` still on the stage and used to skip the replayed `mc1` and `mc2`. Now, when a replayed Place names another sprite
with another ratio, and the stage clip's own Place tag comes later in the replay, the stage clip steps aside. It returns at its own tag, or at the end of the
replay (`ng_rewind_shadow_park`, `_match`, `_finish`, `tag.c:13350-13420`). The replayed clips are placed and removed for real, so they initialize and unload.

**Instance numbers work differently from the brief's description.** It is not the short-lived clips that use them up: those are named. A replayed Place of an
**unnamed** sprite takes a number even when the stage clip survives and keeps its own name. The golden shows it twice: `/instance3` after the root rewind, and
`/instance9` after one loop of a two-frame clip. (`ng_rewind_take_instance_number`, `tag.c:13426`.) It applies to sprites only; buttons and text
fields are unrecorded, hence the oracle request.

**Why rules D and E stay.** Over the 39 loop, action_order and displaylist_depths rows:

| rule off | rows lost |
|---|---|
| D, `SWF_REPLAY_REMOVE` | `loop_test6`, `loop_test7`, `loop_test10` |
| E, `SWF_GOTO_LOAD_SLOT` | `action_execution_order_test6` |

D is the Remove half of the same replay: it ends the short-lived clip, also when nothing was on the stage at that depth. The shadow slot depends on it and
switches itself off with it. E decides where a load event sits in the queue, which the display list has no say in.

**This is a per-depth slot, not a full shadow list.** Stage clips step aside only when a replayed sprite would otherwise be skipped. A stage clip with the
same ratio as the replayed one still absorbs it, as before; most movies have ratio 0 everywhere, so they do not change. No golden asks for more. A full list
would need a recording of a rewind over same-ratio clips first.

## Browser arms

No browser was run. As a compile check, `action.c`, `action_queue.c`, `tag.c` and `swf.c` were put through a syntax check in the browser configuration with stub
Emscripten headers: the errors are the same as master's, all from the stubs. That is not a real Emscripten build.

| piece | browser |
|---|---|
| Init actions at the tag, ImportAssets at the tag | on. `actionDrainAllInPriorityOrder` (`action_queue.c:340`) now runs queued init actions **before** the browser's early class-constructor pass, which looks up the classes they register |
| `onConstruct`, duplicated class clips, first `__proto__` read | on (shared code) |
| Shadow slot, instance numbers | **left out**: both live in the "survives the rewind" blocks of `tagPlaceObject2` and `tagPlaceObject2Ratio`, compiled only for `NO_GRAPHICS \|\| OFFSCREEN_RENDER` |

Completion mechanism for the two left out: port those two blocks to the browser first; the new calls are already inside them. Before a Pages deploy,
load one AS2 class movie in a browser, since the first row changes when classes register there. Each switch also has a compile-time form,
`-D<SWITCH>_OFF`.

## Refuted

- "Init actions run when the sprite is first instantiated": two goldens above.
- "The transient clips consume the instance numbers": the unnamed survivors do.
- "The shadow list replaces rules D and E": both tables' rows above.

## New unclaimed leads

- The browser has no "survives the rewind" handling in the two Place functions, so a rewind there still differs from the native builds.
- Ruffle fails all five ledger rows. The queue rule above is small enough to report upstream.

## LOCAL ORACLE REQUESTS

Run `python3 w2-init-action-order-oracle/build.py` first; it writes the SWFs beside itself. Trace only, direct, 8 frames. None blocks landing.

1. FLASH: `init_proto_v6.swf`, `init_proto_v7.swf`, `init_proto_v8.swf`. Compare lines 1-6. Ours: v6 prints false, false, false, true, false, true; v7 and v8 print
   true, false, true, false, false, true. If Flash's v6 matches v7, drop the `g_swf_version < 7` test in `initFirstProtoRead`; if line 5 is true, drop the
   `g_mc_global_read` test.
2. FLASH: `init_onconstruct_v7.swf`. Does `inherited onConstruct` print for clips `a` and `b`, and for `c` in frame 2? Ours prints it for none of them.
3. FLASH: `rewind_numbers_{sprite,button,text}.swf` against their `_control` twins. Compare the `probe clip:` line. Ours: sprite 3 against control 2, button 3
   against 3, text 2 against 2. If button or text is one higher than its control in Flash, widen the type test in `ng_rewind_take_instance_number`.
