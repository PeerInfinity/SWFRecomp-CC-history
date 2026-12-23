# w1-avm1-lazy-proto — AVM1 lazy native prototype members, `XML.loaded`, own `_listeners`, button and removed-clip rows

Base: `origin/master` `f5e4b8a4`. Upstream Ruffle: `3e5914c74`. Patch: `w1-avm1-lazy-proto.patch`.

**New files** (all under `ruffle-tests/tests/swfs/regression/`; golden = existing FP32 LNX captures from s30):
- `avm1_native_residue_probe_swf5/{test.swf,output.txt,test.toml,create_test_swf.py}`
- `avm1_native_residue_probe_swf6/{…same four…}`
- `avm1_native_residue_probe_swf8/{…same four…}`

plus this report and the patch. The patch file is text, so take the three `test.swf` files from the branch commit.

## 1. Verdicts

| Item | Verdict |
|---|---|
| Lazy prototype members (6 rows) | **GO**, all 6 pass |
| `xml_loaded` | **GO**, passes |
| `text_field_movie_clip_loader_own_listeners` | **GO**, passes |
| `button_nested` | **GO**, passes |
| `unload_movie_removed_clip_targets` | **GO**, passes |
| `global_proto_decls` | not a flip, as expected: 202 → 196 diff lines (§5) |
| Rider: `for (k in Object)` lists nothing | **GO**, landed with the three FP32 fixtures above |
| Rider: `Error.prototype` own slots | **not done** (§8) |
| Rider: L-b, `XML.prototype` is a real XML node | **not done**; it did not fall out of `xml_loaded` (§8) |

Price: **+9 mismatch → pass, +1 ruffle_matched → pass, +3 new regression rows, 0 losses found.**

## 2. Headline rows, before and after

Same box, clean `origin/master` worktree against the patch. Graphics and no-graphics gave the same status on every row.

| Row (`avm1/`) | before | after |
|---|---|---|
| `button_prototype_lazy` | mismatch | **pass** |
| `lazy_prototype_primitive` | mismatch | **pass** |
| `netstream_prototype_lazy` | ruffle_matched | **pass** |
| `print_job_prototype_lazy` | mismatch | **pass** |
| `text_field_prototype_lazy` | mismatch | **pass** |
| `xml_prototype_lazy` | mismatch | **pass** |
| `xml_loaded` | mismatch | **pass** |
| `text_field_movie_clip_loader_own_listeners` | mismatch | **pass** |
| `button_nested` | mismatch | **pass** |
| `unload_movie_removed_clip_targets` | mismatch | **pass** |
| `lazy_prototype_shared`, `text_format_prototype_lazy`, `video_prototype_lazy`, `video_prototype_lazy_swf6_child` | pass | pass |
| `global_proto_decls` | mismatch | mismatch |

## 3. EXPECTED-FLIP LEDGER

**Trace (both modes)**
- mismatch → pass: `avm1/button_prototype_lazy`, `avm1/lazy_prototype_primitive`, `avm1/print_job_prototype_lazy`,
  `avm1/text_field_prototype_lazy`, `avm1/xml_prototype_lazy`, `avm1/xml_loaded`,
  `avm1/text_field_movie_clip_loader_own_listeners`, `avm1/button_nested`, `avm1/unload_movie_removed_clip_targets`
- ruffle_matched → pass: `avm1/netstream_prototype_lazy`
- new rows, pass: `regression/avm1_native_residue_probe_swf5`, `_swf6`, `_swf8`
- same status, output moves toward Flash: `avm1/global_proto_decls`, `avm1/global_instance_decls`, gnash `argstest-v6/v7/v8`
- pass → anything: none expected

**Pixels**: none expected to move. The canary is md5-identical.

## 4. Mechanism

One model for all seven classes (Ruffle `property_decl::define_lazy_proto_properties`). When the native constructor
runs, or a button or text field is placed, the accessor members are defined on the object held in the instance's own
`__proto__`: at most once per prototype object, whichever class comes first; existing values are replaced; a deleted
member stays deleted; a primitive prototype receives nothing. Through `super()` that object is the subclass prototype.

Owners, `SWFModernRuntime/src/actionmodern/action.c` unless noted:

| What | Where |
|---|---|
| Core: `lazyProtoDefine` (once-per-object bit `ASObject.lazy_props_defined`, `include/actionmodern/object.h`) | :18310 |
| Which value `new C()` links (`prototype` as stored, primitives included) | `nativeCtorPrototypeValue` :18324 |
| Member lists | TextField :18560, XML :22748, PrintJob :45977, NetStream :46612, Video :47094, Button :47196 |
| Constructor step shared by `new`, blank-name `NewMethod` and `super()` | `nativeCtorInit` :47231, `nativeConstruct` :47273 |
| Button placement | `actionOnButtonPlaced` :47343, called from `libswf/tag_stubs.c` `ng_on_place_object2` and `attachMovie` |
| `XML.loaded` / `status` answer only for real XML documents; the parse runs before the members are defined | `xmlInitDocument` :22946 |
| Own `_listeners` holding the object itself (TextField, MovieClipLoader) | `installOwnListeners` :45629 |
| `_root.createTextField(...)` (method form) skipped the broadcaster and the lazy members; the function form did not | search `Own \`_listeners\` and the lazy prototype members` |
| TextFormat's stored fields no longer count as own members | `avm1XmlOwnSlotIsNative` :20859 |
| Frame properties are `undefined` on a button, and do not fall through to `_root`'s | `MC_HAS_FRAMES` :32835, `getMCBuiltinProperty` :70294 |
| Removed clip as a target | below |
| `_global.Object`'s own `__proto__`/`constructor` are DONT_ENUM | `ensureGlobalInit`, "Fix Object constructor" |

**Removed-clip targets.** A reference to a removed clip is an empty path. `unloadMovie(ref)`, `loadMovie` and
`loadVariables` with one act on the calling clip, and on nothing if that clip is removed too (`gu2EmptyPathTarget` :59659).
`tellTarget(ref)` from a removed clip's script has no target, so `_target` reads `undefined`; a failed *string* target
still reads `/`, which gnash `opcode_guard_test` needs (`scriptClipRemoved` :37820, `actionSetTarget2` :56382).
Unloading a clip through this opcode now also removes the clips below it. They are marked when the script asks and
removed when the deferred unload runs, so a clip created in between stays (:26933, :26941).

**The generated table was not changed.** `scripts/gen_avm1_native_table.py` and `setupNativeFuncOwnProps` are untouched.

## 5. What moved in the unflipped guard rows

| Row | diff lines before → after | What moved |
|---|---|---|
| `global_proto_decls` | 202 → 196 | `TextField.prototype` gains `filters`, `sharpness`, `thickness`, `antiAliasType`, `gridFitType` (own, READ_ONLY); `Button.prototype` loses the startup `tabIndex` |
| `global_instance_decls` | 159 → 108 | PrintJob, TextFormat and TextField instances list their lazy members and no longer `__proto__`/`__constructor__`; `_listeners` is not listed |
| `argstest-v6` / `v7` / `v8` (vs `output.fp32.txt`) | 2169 → 2136 / 2274 → 2243 / 2339 → 2306 | the TextFormat and TextField member blocks appear |

(Counts are changed lines in a plain `diff` against the golden, so they are not comparable with s30's ~878.)
One line in `argstest` moves the other way: FP32 lists `__constructor__` on TextFormat and TextField instances there, we
no longer do, while `global_instance_decls` (also Flash) does not list it. The two goldens unhide differently; see leads.

## 6. Gate

**Guard sweep, graphics, before/after, comparing the full saved output and not only the status: 616 rows**
(322 `avm1`, 188 `from_gnash`, 106 `regression`). That is over the ~40-test guideline. The scope is s30's own two sweep
lists for these functions plus the families this patch touches (buttons, text fields, loadMovie/unloadMovie, targets,
listeners, XML), because the brief asks for every decls / globals / native_objects / gnash row. `-P 2` throughout.
Result: the 10 headline flips, the 5 rows in §5, and nothing else, after two fixes described here.

- The sweep caught **`textfield_props_swf6` and `textfield_props_swf7` pass → mismatch** in an intermediate build:
  the five startup members were READ_ONLY at every version, and below SWF8 a field's own write must win. They are now
  READ_ONLY from SWF8 only. Both rows pass again.
- Two edits (that one, and hiding `_listeners` from an ASSetPropFlags unhide) landed while the sweep was running, so
  part of the sweep ran on an earlier build. The 124 rows those edits can reach (TextField, listeners, decls, globals,
  native_objects, argstest) were re-run on the final source: no losses. The other rows were not re-run.
- `avm1/__framework__` is a harness error on both sides (`TypeError`), not a test.

**Regression suite:** 106 rows in the sweep, no change. New fixtures pass 3/3 in both modes; on clean
`f5e4b8a4` all three fail on line 21 only (`Object keys: __proto__,constructor,`).
**No-graphics** (`tag_stubs.c` is touched): 28 rows, before and after: the headline set, the fixtures,
`textfield_props_swf6/7`, `unload`, `unloadmovie`, `global_instance_decls`, `ButtonEventsTest`, `ButtonPropertiesTest`,
`opcode_guard_test` and two regression rows. Same 10 flips, no losses.

**Render canary** (`render_canary_tests.txt`, md5): 205 tests, 270 comparisons, before and after: **270 identical, 0 differ**,
no trace-status or image-status change.

No covering member was added to the canary list: this change has no pixel effect to cover.

**Against the moved master.** `origin/master` advanced to `dcdf7534` while this ran, including a change to clip removal
(`99162544`), which this patch's unload code sits next to. The branch merges into it with no conflict. In a local trial merge
(not pushed) 62 rows were run in graphics: the headline rows, the fixtures and the unload, removed-clip and target families.
All have the same status as on this branch. The recompiler was not rebuilt there, and the full sweep and the canary were
run only on the original base.

## 7. Refutations
- "`global_instance_decls` differs only on a host-timezone Date line" (comment in `ruffle-tests/ignored_tests.txt`): on
  this box it differs on 108 lines after the patch, 159 before.
- L-b does not fall out of `xml_loaded`: that row passes with `XML.prototype` still a plain object.

## 8. Unfinished, with completion mechanism
- **`Error.prototype.name/message` as own slots, `Error.prototype` own on `_global.Error`** (7 dump lines, no corpus row).
  There are two Error constructors: a function-local static in `actionGetVariable` and the `_global` one. Merge them the
  way s30 merged `Object` (`g_object_ctor_ref`), then add the slots. Guard: gnash `Error-v*`.
- **L-b, `XML.prototype` as a real XML node**: build it with `xml_create_node` in `initXMLPrototype`. The accessors
  already answer only for `NATIVE_XML`, so check `xml_loaded` and `xml_prototype_lazy`, which rely on that.
- **NetStream `decodedFrames`, `videocodec`, `audiocodec`** return `undefined`: no FP32 value was available.
- **NetStream getters on a stream whose prototype was replaced** return `undefined`, because `nsIsNetStreamInstance` tests
  the built-in prototype. Fix: give streams a `native_type` and test that.
- **Placed (timeline) text fields under a replaced `_global.TextField`** still behave as native, and unnamed text fields do
  not trigger the lazy members. A button placed under the stock prototype still sees a `Button.prototype` replaced later.
- **`NetStream(nc)` as a plain function** defines nothing; only the `o.f(nc)` form is modelled.
- **`new XML(1)`** does not convert a non-string argument to text (already so before this patch).

## New unclaimed leads
- `Button.prototype` still has our 8 `on*` placeholders; Flash has none. gnash `ButtonEventsTest` depends on
  the placeholders, so they need a read-side fallback first. 8 lines in `global_instance_decls`.
- TextFormat member order: Flash lists `getTextExtent` first, and `kerning`/`letterSpacing` as inherited, not own.
- Whether `__constructor__` is hidden on native instances depends on how the unhide is done (§5): compare the ASSetPropFlags
  masks used by `global_instance_decls` and gnash `argstest`.
- The method form `mc.unloadMovie()` and `MovieClipLoader.unloadClip` do not remove the clips below the target; only the
  opcode does now. Not probed against Flash.

## LOCAL ORACLE REQUESTS
None. The three NetStream values above need a stream that is actually playing, which is a separate probe.
