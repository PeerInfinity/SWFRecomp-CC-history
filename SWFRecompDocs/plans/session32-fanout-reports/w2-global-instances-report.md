# w2-global-instances: instances made by native constructors, and children of the other version group

Session 32, wave 2, implementation. The patch applies to `origin/master` at `7d1a66d7`. The gate and canary ran on `995cf1ef5`; the commits after it change LOW-quality strokes and AVM2, and only the headline tests were rerun on them. First measured on `b2dad808`, which holds the wave 1 patch.
Upstream Ruffle tests: `8ac301c9348f11229d988b301eec4727d758e2fe`.

## Verdicts

| # | Item | Verdict | Flip |
|---|---|---|---|
| 1 | `avm1/global_instance_decls` | **GO, done** | `ruffle_matched` -> **`pass`**, both modes |
| 2 | gnash `argstest-v6`, `-v7`, `-v8` | **GO, done as far as it goes** | `output_mismatch` -> **`ruffle_matched`**, both modes; 64 / 64 / 144 differing lines -> **3 / 3 / 3** |
| 3 | child movies of the other version group | **GO, done** | all 7 FP32 captures match; they are now 7 `regression/` fixtures |
| 4 | first `new Color` replaces a script's `getRGB` | **GO, done** | no corpus row; no Flash capture yet (oracle request 1) |
| 5 | `avm1/global_proto_decls_delete` | **no code change; golden fix handed over** | `ruffle_matched` -> `pass` once the golden is replaced |

Start-up did not get slower: `avm1/as2_oop` 6,241,891 -> 6,240,083 instructions (section 6).

## New files

- `ruffle-tests/tests/swfs/regression/`, each with `test.swf`, `output.txt`, `test.toml`, and `child.swf` where it loads a child:
  `avm1_native_identity_v8`, `avm1_native_identity_v6root_v8child`, `avm1_native_identity_v8root_v6child`,
  `avm1_native_script_v6child_v6root`, `avm1_native_script_v8child_v8root`, `avm1_native_script_v6child_v8root`, `avm1_native_script_v8child_v6root`.
  The patch was made with `git diff --binary`, so it holds the SWFs; the same files are on the branch.
- `SWFRecompDocs/plans/session32-fanout-reports/w2-global-instances-oracle/`: `mk_probe.py`, `avm1asm.py`, `probe_v6.swf`, `_v7`, `_v8`, `_v9`, `_v10`, `_v15` (oracle requests).
- `w2-global-instances-report.md`, `w2-global-instances.patch`.

Changed: `SWFModernRuntime/src/actionmodern/action.c`, `SWFModernRuntime/src/actionmodern/date.c` (one loop), `ruffle-tests/tests/swfs/regression/README.md` (two lines).

## 1. Before and after

Same box, `origin/master` against the patch. The counts are matching lines / expected lines as `verify_output.py` prints them (by position, so one inserted line costs many). The two modes gave the same result on every row.

| Test | Before | After |
|---|---|---|
| `avm1/global_instance_decls` | `ruffle_matched` 80/758 (65 differing lines) | **`pass`** 758/758 |
| gnash `argstest-v6` | `output_mismatch` 821/2192 (64) | **`ruffle_matched`** 1673/2192 (3) |
| gnash `argstest-v7` | `output_mismatch` 813/2061 (64) | **`ruffle_matched`** 1533/2061 (3) |
| gnash `argstest-v8` | `output_mismatch` 225/2434 (144) | **`ruffle_matched`** 1906/2434 (3) |
| `avm1/global_proto_decls_delete` | `ruffle_matched` 1282/4158 (4) | unchanged |
| `avm1/global_proto_decls` | `pass` | `pass` |
| `regression/avm1_native_identity_v8` | `pass` | `pass` |
| `regression/avm1_native_identity_v6root_v8child` | `output_mismatch` 91/92 | **`pass`** |
| `regression/avm1_native_identity_v8root_v6child` | `output_mismatch` 91/92 | **`pass`** |
| `regression/avm1_native_script_v6child_v6root` | `pass` | `pass` |
| `regression/avm1_native_script_v8child_v8root` | `pass` | `pass` |
| `regression/avm1_native_script_v6child_v8root` | `output_mismatch` 30/31 | **`pass`** |
| `regression/avm1_native_script_v8child_v6root` | `output_mismatch` 28/31 | **`pass`** |

"Differing lines" is `diff` output, counted on both sides.

## 2. The constructor rules (items 1 and 2)

All in `action.c`, unless named. Each value is in the FP32 golden of `global_instance_decls` or in `output.fp32.txt` of an `argstest`.

| Class | Rule | Function |
|---|---|---|
| `TextFormat`, filters, `ColorTransform` | The fields list from the prototype, in its order, and never as own members. `kerning` and `letterSpacing` join the lazy fields from SWF 8 | `avm1EnumHidesOwnSlot`, `avm1XmlOwnSlotIsNative`, `textFormatDefineLazyProps` |
| `Sound` | `checkPolicyFile` is native storage, not an own member | `avm1XmlOwnSlotIsNative` |
| `FileReference`, `FileReferenceList` | Own members in Flash's order, and locked; also through `super()` and for the items of a list | `filerefDefineOwnMembers` |
| `System.Product` | Keeps its first argument as `name`; every own member is hidden and locked | `builtin_system_product_ctor` |
| `FileReference()` and `System.Product()` as plain calls | The body runs on the scope object the function was found on. In `argstest` that locks the caller's own `name` to undefined, which is why Flash prints "Trying to construct undefined" there | `actionCallFunctionImpl` |
| `Color` | `target` is hidden and locked | `colorConstructor` |
| `NetConnection` | `isConnected` and `uri` never list; an enumerable `contentType` | `netConnectionInitInstance` |
| `XMLSocket` | `timeout` 20000 from SWF 10 (the boundary is a guess between 9 and 15) | `avm1FinishNativeInstance` |
| filters | `distance`, `divisor`, `bias` turn a string into a number | filter setter |
| `XMLNode` | Made without arguments through a variable it holds no node: `toString` gives `[type Object]` | `xmlIsNonNode` |
| `flash.automation.Configuration` | `toString` gives `[AutomationConfiguration]` | `builtin_autoconfig_toString` |
| `StageCapture`, `LoadVars`, `Date` | `toString` / `valueOf` are hidden | `initFlashPackage`, `initLoadVarsPrototype`, `date.c` `initDatePrototype` |
| `Button` | `tabIndex` is read-only | `buttonDefineLazyProps` |
| `TextField.prototype`, broadcasters, `Function.prototype` | Flash's creation order where the native table's reorder comes too early | `initTextFieldPrototype`, `installAsBroadcaster` |

`avm1FinishNativeInstance` is called from both generic arms of `new` (`actionNewObjectImpl`, `actionNewMethod`), so `new X()` and `new a.B()` agree.

**What is left in `argstest`** (the same 3 lines in each file):

| Lines | Kind |
|---|---|
| `testing _global.System.capabilities.manufacturer(string)`, 2 lines (one place in ours, another in the golden) | **Host difference**: the golden is a Windows capture; the Linux captures of `global_proto_decls_delete` have our order (`ACCEPTED_DIFFS.md` Category 15) |
| `testing _global.o(null)`, 1 line, missing in ours | **Not a host difference**: Flash visits `_global.o` a second time after `new Number()`, from a value left on its stack |

**Zero is out of reach while the host pair stands. NO-GO on the last line.** Completion mechanism: copy Flash's stack state after `new Number()` in a `for..in`, for one line in a row that still cannot pass.

## 3. Children of the other version group (item 3)

| Capture asks | Mechanism now |
|---|---|
| `System.Product` is not the root's | `secondaryGlobalFill` makes a second `System` object. `useCodepage` and `exactSettings` stay one player setting: a write to either object reaches both |
| `t instanceof TextField`, and `extTextField` is found | `nativeCtorPrototypeValue` takes the running movie's own class for objects that the player makes itself |
| `NetStream.time` is 0 | `nsIsNetStreamInstance` knows the second `NetStream.prototype`; the getters used to answer for the first only |

**The captures differ from the brief for one direction.** An SWF 8 child of an SWF 6 root gets its own `TextField` (`tf ... true`). An SWF 6 child of an SWF 8 root gets the **root's**
(`gb_other_v6.lnx.txt`: `tf ... false`, `ext TextField` empty). The patch follows the captures in both directions.

`getTextFormat()` results and players' own `XML` objects use the same function, so they follow the same rule; no capture covers them.

All seven captures match line for line. The fixtures set `mock_timezone` to US Pacific, as the captures were made there.

## 4. `Color.prototype` (item 4)

`initColorPrototype` put the real methods over the prototype at the first `new Color`. The start-up builder (`initColorStubPrototype`) now installs the real methods itself, so nothing is replaced later.
The prototype is still built when it was before.

Flash's `Color` methods are locked, so a plain `Color.prototype.getRGB = f` is refused, before and after. The bug needs an `ASSetPropFlags` unlock first. With it (`probe_v8.swf`):

| | Before | After |
|---|---|---|
| `c.getRGB()` after the script's own `getRGB` | `0` | `own` |
| `c.getTransform` after `delete Color.prototype.getTransform` | came back | `undefined` |

There is no Flash capture, so this is not a `regression/` fixture yet: oracle request 1.

## 5. `global_proto_decls_delete` (item 5)

Against the FP32 capture `wave-1-captures/proto_decls_delete.lnx.txt`, ours lacks exactly two lines and differs in nothing else, `manufacturer` included:

- capture line 1287, `Warning: 'i' has no property 'prototype'`, after `Testing _global.Stage.fullScreenSourceRect`
- capture line 3359, the same text, after `Testing _global.o`

Both are the debug player's own warnings, printed because the capture ran with `--log-warnings`; no script prints them.

**flash_fixes candidate (`fixes.json` not edited):** replace `avm1/global_proto_decls_delete/output.txt` with the capture without those two lines. That file is byte-identical to our output:

```bash
grep -v "^Warning: 'i' has no property 'prototype'$" wave-1-captures/proto_decls_delete.lnx.txt
```

`ACCEPTED_DIFFS.md` Category 15 says "no swap" for this row, because the golden is a real Windows capture. Replacing it changes that decision, so it is the coordinator's call.
Printing the warnings from the runtime instead: **NO-GO**. Completion mechanism: a debug-player warning channel, for two lines.

## 6. Start-up cost

callgrind, -O2, `avm1/as2_oop`, no-graphics:

| Base | Before | After |
|---|---|---|
| `96651008` | 6,241,891 | **6,240,083** (-0.03%) |
| `b2dad808` | 6,265,149 | 6,265,506 (+0.01%) |

Not repeated on the final base; what master added after `96651008` is mostly AVM2 and gradient work.

## 7. Checks

All on this box, tests at `-O0`, against the final merged tree unless said.

| Check | Result |
|---|---|
| Gate, graphics | 989 rows: 978 `pass`, 10 `ruffle_matched`, 1 `output_mismatch`. **No regression.** Only the four rows of section 8 changed status |
| Gate, no-graphics | 989 rows: the same counts and the same four rows |
| gnash variant rows (`__<variant>`), no-graphics | 128 rows of `actionscript.all`, all with the status of master's last CI results |
| `regression/` rows in the gate | 354, all `pass`, both modes |
| Render canary, graphics | 254 tests, 317 pictures: **317 identical**, no trace or image status change |

- **What the gate holds:** all 243 rows of gnash `actionscript.all`, 392 rows of `avm1` picked by name (natives, prototypes, XML, filters, versions, children and the like), and the AVM1 rows of `regression/`. It is a pattern of this slot that is wider than the 391 rows of wave 1, whose list is not in the history repo; I did not check it against that list.
- **How the before side was read:** a row that passes with the patch cannot be a regression, so `origin/master` was run only where the patched row did not pass, plus about 440 rows of the first run. On `b2dad808` the outputs of those rows are identical except for the four in section 8.
- **One false alarm:** `avm1/add_property` gave `runtime_error` once, in graphics. Two of my own legs recompiled the same test directory at the same moment (`FileNotFoundError` on `RecompiledScripts`). It passes 3 of 3 alone, on both trees.
- **The canary was run twice.** The first run missed the suites that were not downloaded yet, so only the second counts.

## 8. Expected-flip ledger

Trace axis, both modes:

| Test | From | To |
|---|---|---|
| `avm1/global_instance_decls` | `ruffle_matched` | `pass` |
| `from_gnash/actionscript.all/argstest-v6` | `output_mismatch` | `ruffle_matched` |
| `from_gnash/actionscript.all/argstest-v7` | `output_mismatch` | `ruffle_matched` |
| `from_gnash/actionscript.all/argstest-v8` | `output_mismatch` | `ruffle_matched` |
| the seven `regression/avm1_native_*` fixtures above | new | `pass` |

The 16 `argstest` variant rows (`__<variant>`) have goldens of older players: they stay `output_mismatch`, with other line counts.

Pixel axis: **no change expected.** Any other row that moves is not from this patch, or is a regression.

`ruffle-tests/ignored_tests.txt` still lists `global_instance_decls` and `global_proto_decls`, which now pass; the three `argstest` notes in `GNASH_ACCEPTED_DIFFS.md` ("5000+ lines") are out of date. Not edited here.

## 9. Overlap with siblings

Master gained `w2-avm1-paths` while this ran. It had its own `builtin_product_ctor`, and `asnativeConstruct` calls in three of the same constructors. The merge keeps this slot's constructor for `System.Product`
(it does the same and also locks the other members) and keeps master's `asnativeConstruct` calls after this slot's own-member setup.

## 10. New unclaimed leads

- `new XMLNode()` by name still builds an element (`< />`), while the same through a variable gives `[type Object]` as the golden shows. In Flash both are one constructor. Oracle request 1 covers 0, 1 and 2 arguments.
- `XMLSocket.timeout` is only a value here; it does not limit a connection.
- An SWF 6 root builds no `TextField.StyleSheet` or `replaceText`, so an SWF 8 child of it has neither (open since session 31).
- `avm1/globals_monkeypatch` is `output_mismatch` on master and with the patch, with the same output. Not investigated.

## LOCAL ORACLE REQUESTS

1. FLASH: `w2-global-instances-oracle/probe_v6.swf`, `_v7`, `_v8`, `_v9`, `_v10`, `_v15`, trace, 1 frame, direct, no `--log-warnings`. They decide, in this order of use:
   - `Color` lines: item 4, and whether the fixture can be made;
   - `NetConnection contentType`: we print `application/x-fcs`; the golden shows the member, not its value;
   - `FileReferenceList fileList` and `.length`: ours is an array holding one undefined, inferred from the golden's `typeof`;
   - `XMLSocket timeout`: at which SWF version it appears;
   - `Configuration valueOf`;
   - `XMLNode/0`, `/1`, `/2`: whether a node is built.
