# s31 w2-version-gating-land: AVM1 native members hidden below their SWF version

Base of the patch: `origin/master` `e066583c` (the interim 3 merge). The work was developed and first measured on `a6c2271e3`; master moved during the
session, so it was merged at `cea7c536` and measured again (§4), then merged at `e066583c` (two small commits in `tag.c` and
`swf.cpp`) and smoke-tested only. One textual conflict: `addNoToStringIsEmpty` and the sibling's
`swf5FunctionIsUndefined` were added at the same place above `actionAdd2`; both are kept. Upstream Ruffle: `05ed8059a` (avm1, from_gnash, from_shumway), `a2040c9ae` (avm2, visual, text, fonts;
downloaded later, for the canary only). Both legs used the same files. Line and member counts below: `origin/master` means `a6c2271e3`.

**New files** (all in the patch; made with `git diff --binary`, so it carries the `test.swf` files too):
- `SWFModernRuntime/include/actionmodern/avm1_native_min_swf.inc` (generated, included only by `action.c`, so no build list changes)
- `ruffle-tests/tests/swfs/regression/_lib/avm1_gating_probe.py`, `_lib/avm1_gating_asm.py`, `_lib/avm1_gating_members.tsv` (fixture generator)
- `ruffle-tests/tests/swfs/regression/avm1_version_gating_observers_swf{5,6,7}/{test.swf,output.txt,test.toml}`
- `ruffle-tests/tests/swfs/regression/avm1_version_gating_presence_swf{5,6,7,8,10}/{test.swf,output.txt,test.toml}`

**Changed:** `SWFModernRuntime/src/actionmodern/action.c`, `scripts/gen_avm1_native_table.py`, `ruffle-tests/tests/swfs/regression/README.md`.
The patch also covers the last two, which are outside the path list in the brief.

**Applying:** plain `git apply`. It warns about trailing whitespace in the captured goldens; do not use `--whitespace=fix`, which would change them.

**Grading:** AVM1 runtime only. No recompiler emission and no AVM2 change, so `categories=all`, graphics. No no-graphics-only code is touched.

## 1. Verdicts

| Item | Verdict |
|---|---|
| 1. `min_swf` column with the measured 9 / 10 split | **GO**, landed: 200 rows |
| 2. Clip and text-field instance accessors below SWF8 | **GO**, landed. Text fields and buttons follow the clip rule but were not captured (§8) |
| 3. Hide-bit rules of `observers.v5/v6/v7` | **GO**, landed: 0 differing lines at all three versions |
| 4. `MovieClip.prototype.useHandCursor`, `XMLNode.prototype.nodeValue` | **GO**, landed |
| 5. SWF5 states | **GO**, landed: 165 differing members to 0, no loss on any gnash v5 row |
| 6. `"" + obj` with no visible `toString` is `""` at SWF5/6 | **GO**, landed. SWF7+ unchanged: no capture has such an object there |
| 7. `varToDouble` on strings | **GO**, landed |
| Lazy installers and the tag hook | checked: none needs a new call (§5) |
| Extra: one `Error` constructor, `Error.prototype` own slots | **GO**, landed |
| Extra: `Button.prototype` `on*` placeholders removed | **GO**, landed |
| Thin secondary `_global` | not mine; priced in §7 |

Price: **0 corpus flips, 0 losses, +8 regression rows.** The gain is in member counts against FP32.

### Members that differ from FP32 (`presence`, 1,785 members per version)

| SWF | `origin/master` | prototype alone | this patch |
|---|---|---|---|
| 5 | 203 | 165 | **0** |
| 6 | 40 | 2 | **0** |
| 7 | 24 | 2 | **0** |
| 8 | 10 | 2 | **0** |
| 9 | not run | 7 | **0** |
| 10 | 2 | 2 | **0** |

### Lines that differ from FP32 (`diff | grep -c '^[<>]'`, no-graphics)

| Probe or corpus bytecode | `origin/master` | this patch |
|---|---|---|
| `observers` v5 / v6 / v7 | 136 / 140 / 120 | **0 / 0 / 0** |
| `observers` v8 / v9 / v10 (prototype alone: 24 / 58 / 18) | not run | **4 / 10 / 10** (§8) |
| `global_proto_decls` at SWF 6 / 7 / 8 | 317 / 252 / 218 | **169 / 167 / 181** |
| `global_proto_decls_delete` at SWF 6 / 7 / 8 | 127 / 101 / 75 | **87 / 85 / 71** |
| `global_proto_decls` (corpus, SWF15) | 196 | **181** |
| `global_proto_decls_delete` (corpus, SWF15) | 70 | **66** |
| `global_instance_decls` (corpus) | 107 | **94** |
| gnash `argstest-v6` against `output.fp32.txt` | 2134 | **2057** |

## 2. Headline rows, before and after

Same box: a clean `origin/master` worktree against the patch.

| Row | before | after |
|---|---|---|
| `regression/avm1_version_gating_observers_swf5`, `_swf6`, `_swf7` | mismatch | **pass** (both modes) |
| `regression/avm1_version_gating_presence_swf5`, `_swf6`, `_swf7`, `_swf8`, `_swf10` | mismatch | **pass** (both modes) |
| `avm1/global_proto_decls`, `avm1/global_proto_decls_delete` | mismatch | mismatch, closer |
| `avm1/global_instance_decls` | ruffle_matched | ruffle_matched, closer |
| gnash `Error-v5`, `-v6`, `-v7`, `-v8` | pass | pass |
| gnash `ButtonEventsTest` | ruffle_matched | ruffle_matched, output identical |
| gnash `argstest-v5` | pass | pass |
| gnash `argstest-v6` and its 7 `__fp*` rows (ignored rows) | mismatch | mismatch, closer |
| gnash `argstest-v7`, `-v8` (ignored rows) | mismatch (2243, 2308 lines from `output.fp32.txt`) | mismatch, closer (2175, 2288) |

## 3. EXPECTED-FLIP LEDGER

**Trace (both modes)**
- new rows, pass: the 8 `regression/avm1_version_gating_*` rows
- same status, output moves: `avm1/global_proto_decls`, `avm1/global_proto_decls_delete`, `avm1/global_instance_decls`, gnash
  `argstest-v6` (all variants), `argstest-v7`, `argstest-v8`
- pass or ruffle_matched to anything else: **none expected**

**Pixels:** none expected to move.

## 4. Gates

| Gate | Rows | Result |
|---|---|---|
| no-graphics | 615: 176 whose bytecode names a gated member, 152 family rows, 287 other gnash v5/v6 rows, `__<variant>` rows included | **0 status changes** (476 pass, 102 ruffle_matched, 37 mismatch in both legs) |
| graphics | 328: the first two classes | **0 status changes** (259 pass, 55 ruffle_matched, 14 mismatch in both legs) |
| SWF5 | 124 rows, part of the 615 | **0 status changes, 0 output changes** |
| regression suite, AVM1 rows not already above | 184 | **0 status changes, 0 output changes** (183 pass; `avm1_hittest_hairline` mismatch in both legs, fixed on master since) |
| render canary (md5) | 208 tests, 276 images | **276 identical, 0 differ** |

These sets contain and widen the prototype report's 190 + 75. In the 615 and the 328, the only rows whose text changed are the decls
and `argstest-v6` rows in §3.

The table is the `a6c2271e3` measurement. **On the merged code (`cea7c536` + this patch):**

| Gate | Rows | Result |
|---|---|---|
| no-graphics | 814: the 615, `argstest-v7/v8`, and the regression suite's `avm1*` rows | **0 losses.** Against the first base, 17 rows moved up and 4 changed text only; the same 21 results come from `cea7c536` without this patch. What this patch moves is exactly the §3 list |
| graphics | 328 | **0 losses.** 8 rows moved up and 2 changed text; the same 10 results come from `cea7c536` without this patch |
| 8 new fixtures, no-graphics | 8 | pass |
| decls at SWF 6/7/8 | 6 | same line counts as in §1 |
| render canary without the AVM2 members | 157 tests, 227 images | **227 identical, 0 differ** |

**At `e066583c`**, only a smoke test: the 8 fixtures, the 3 decls rows, gnash `Error-v5` to `-v8` and `ButtonEventsTest`, both modes. All as expected.

Four graphics rows (`avm1/add_swf5`, gnash `MovieClip-v7`, `__fp10`, `__fp13`) first failed with a missing `RecompiledScripts` directory, because
two of my legs recompiled the same test directory at the same time. Run alone, all four match the base.

**How the legs were run:** `action.c` was compiled once per tree and shared between tests, instead of once per test (a compiler wrapper
on this box, not in the patch; frame size and frame count are supplied by a small second object). On 16 no-graphics rows its output was
byte-identical to the normal build. CI uses the normal build.

## 5. Mechanism

FP32 keeps a native member below its version, with hide bits: it is own, reads `undefined`, and a write replaces it. We already had the
model (`ASProperty.flash_flags`, `FLASH_HIDE_MASK`, `object.c:263-278`); the patch supplies the tags and the arms that bypassed the slot.
Owners, in `SWFModernRuntime/src/actionmodern/action.c`:

| What | Where |
|---|---|
| The column: 130 members at 6, 26 at 7, 32 at 8, 4 at 9, 5 at 10, 3 at "11" (undefined up to SWF10: no hide bit, only the write rule) | `avm1_native_min_swf.inc`; `write_min_swf` in the generator |
| Tagging, primary and secondary `_global` | `avm1MinSwfTagObject`, `avm1MinSwfApply` |
| A write to a hidden accessor opens the slot | `avm1MinSwfOpenForWrite`, called first in `actionSetMember`. A one-word address filter keeps the cost off ordinary objects |
| A write through an inheriting object opens Stage's slot | `avm1MinSwfInheritedWrite` |
| Clip and text-field accessors below SWF8 | `avm1MinSwfMcAccessorHidden`, in the clip arms of `actionSetMember` and `actionGetMemberImpl`; `avm1MinSwfDropFieldDefaults` |
| Clip methods below their version (SWF6 drawing methods included) | `avm1MinSwfMcMethodHidden`, in `actionCallMethod` and `actionCallFunctionImpl` |
| SWF5: a native function inherits nothing | `setupNativeFuncOwnProps` tags its `__proto__` with 0x80 |
| `"" + obj` | `addNoToStringIsEmpty`, in `actionAdd2` |
| Numbers from strings | `varNonF64ToDouble`, behind `varToDouble` |
| `Error` | `errorConstructor`, `makeErrorPrototype`: shared by `_global.Error`, `Error` and `new Error` |

Smaller fixes the captures asked for: `PrintJob.prototype` has no `toString` of its own; a hidden PrintJob method is a function once
unhidden; `cacheAsBitmap` coerces to a boolean; `opaqueBackground` set to a non-numeric string clears it at SWF8+;
`textRenderer.maxLevel` starts at 4; `Sound.prototype.areSoundsInaccessible` is a function hidden below SWF9.

**Lazy installers.** None of the names that the TextField, Button, NetStream, PrintJob, Video, XML and TextFormat lazy lists define is in
the table, so none needs the hook. `initTextFieldPrototype` can run after global init, and it calls the hook.

**`varToDouble` audit** (about 115 callers: drawing calls, clip depths, `gotoAndStop`, `hitTest`, `startDrag`, gradient matrices, filters,
`new Number`, arithmetic). A string or object payload is a pointer, and it was read as a float. Now a string is parsed, a boolean is 0 or 1,
and anything else is 0. Two visible effects:
- a non-numeric string gives NaN, which these callers could already receive from a number;
- `startDrag(true)` at the call site that uses `varToDouble` now locks to the centre; the `true` used to read as 0.

**Kill switch.** `SWF_MIN_SWF=0` still turns the tagging off, but no longer restores all of the old behaviour. It is a debugging aid only.

## 6. Refutations

- **"A write through an instance to a hidden prototype member opens the prototype slot" (VERDICTS) is too wide.** In the captures only
  `Stage.fullScreenWidth` does that. `TextField.prototype.sharpness`, `textRenderer.maxLevel` and the methods stay undefined. The patch limits
  the rule to Stage's four members; three of the four are assumed.
- **The prototype's PrintJob model was wrong at SWF5/6**: `[type Object]` comes from the hidden `__proto__`, not from an own `toString`.
- **`Error.prototype` was not only short of slots**: `Error` and `_global.Error` were two different functions.

## 7. The thin secondary `_global` (not done, priced)

FP32 `mixed_*` captures against this patch: an SWF8 child under an SWF6 root differs on 337 of 1,785 members (342 before), an SWF6 child
under an SWF7 root on 327 (346 before). Nearly all are members we lack (337 and 319), spread over about 25 objects: `Date.prototype` 36, top-level
functions such as `setInterval` and `parseInt` 21, `Sound.prototype` 16, `NetStream.prototype` 13, then `TextField`, `XML`, `String`, `LoadVars` and
`TextSnapshot` prototypes, `SoundCodec` and `textRenderer`. `ensureSecondaryGlobalInit` builds the second `_global` from its own short
list of stubs. Adding members to that list is the wrong shape: the sound fix is to run the same builders as `ensureGlobalInit`, which today use
function-static `ASFunction` objects and "already initialised" flags, so each needs per-global storage first. That is a slot of its
own, medium to large, with a real risk to `Object`/`Array`/`Function` identity between movies. Its gate is the two `mixed_*` captures plus every
row that loads a child of another version. The case that matters in practice is an SWF8 child under an SWF6/7 root using `MovieClipLoader`.

## 8. What is left

| Left | Completion mechanism |
|---|---|
| `observers` v8/v9/v10, 4 lines: `textRenderer.maxLevel` through an object whose `__proto__` is the `textRenderer` **function** | our prototype walk follows only OBJECT `__proto__` values; follow a FUNCTION's `own_props` in `getPropertyWithPrototype` and the setter walk. It touches every lookup, so it needs its own gate |
| `observers` v9/v10, 6 lines: `Stage.fullScreenWidth` is 2048 in the capture, 0 in ours | the capture machine's screen; not a target. This is why v8, v9 and v10 `observers` and v9 `presence` are not fixtures |
| `TextField.StyleSheet` at SWF6 reads undefined after an `ASSetPropFlags` unhide | the class would have to be built at SWF6 without entering `function_registry`, where by-name `new` would find it (`avm1/native_objects_swf6`) |
| Text-field and button accessors below SWF8 | unverified: LOCAL ORACLE REQUEST 1 |

## 9. New unclaimed leads

1. `getPropertyWithPrototype` does not follow a function used as `__proto__` (§8, first row).
2. `System.useCodepage` and `System.exactSettings` are READ_ONLY in FP32 and writable in ours (`avm1/global_proto_decls`).
3. Most of the 181 remaining lines of `avm1/global_proto_decls`: 13 prototypes have no own `constructor`, and the nine `Object.prototype` members are
   missing, or listed in another place, in about 12 sections.

## LOCAL ORACLE REQUESTS

1. **Text field and button instances below SWF8** (FP32 Linux, SWF 6 and 7). Create a field with `createTextField` and place one button. For the
   field: `filters`, `sharpness`, `thickness`, `antiAliasType`, `gridFitType`. For the button: `blendMode`, `cacheAsBitmap`, `filters`, `scale9Grid`.
   Trace each value, write `"W"`, trace it again. Expected: `undefined`, then `W`.
2. **Inherited write to Stage** (SWF 6 to 9): `i.__proto__ = Stage`, then write `fullScreenHeight`, `fullScreenSourceRect` and `wmodeGPU` through `i`
   and trace the type of each on `Stage`. Expected: `string`, as for `fullScreenWidth`.
3. **`"" + obj` at SWF7 and 8** for an object with `__proto__ = null` and no `toString`. Ours keeps `[object Object]` there.

## Regenerating the table and the fixtures

The command for the table is in the docstring of `scripts/gen_avm1_native_table.py`; its main output is still byte-identical.
`_lib/avm1_gating_probe.py` rebuilds the fixture SWFs, byte-identical to the archived probes. The goldens are the `*.lnx.pin.txt` captures in
`SWFRecomp-CC-history:SWFRecompDocs/plans/session31-fanout-reports/w1-local-oracles/w1-version-gating/`.
