# w1-global-builders: native objects under `_global` (session 32, wave 1, diagnosis with prototype)

Base: measured on origin/master `da00181c`; the patch is delivered on `b1cb496b7` (section 5). Upstream Ruffle mirror: `8ac301c9348f11229d988b301eec4727d758e2fe`.
Patch: `w1-global-builders-prototype.patch`. Fixtures and their generators: `w1-global-builders-fixtures/`.
The fixture SWFs are not committed (`*.swf` is gitignored and the rules forbid `git add -f`). `python3 mk_identity.py <dir>` and `python3 mk_differential.py <dir>` in that folder rebuild all 13; checked byte for byte.

## 1. Verdicts

| Item | Verdict | Price |
|---|---|---|
| `avm1/global_proto_decls` | **GO, flips** | 181 differing lines -> 0; `output_mismatch` -> `pass` |
| `avm1/global_proto_decls_delete` | **GO, flips to `ruffle_matched`**, not to a bare pass | 66 -> 4. The 4 left are an accepted host difference (2) and debug-player warnings in the golden (2) |
| `avm1/global_instance_decls` | **HOLD**, stays `ruffle_matched` | 94 -> 65. Eleven small instance rules left, one of them the sibling's (section 4) |
| gnash `argstest-v6`, `-v7`, `-v8` | **NO-GO as flips**, GO as fixes | 2057 -> 64, 2175 -> 64, 2288 -> 144 differing lines |
| Second `_global` built from the first (the builder approach) | **GO** | FP32 `mixed_*` captures: 337 -> 2 and 327 -> 0 wrong members; no corpus row flips |

**The task's premise is half wrong.** None of the six rows ever looks at the secondary `_global`: the three decls rows load no child, and
`argstest` walks the root movie's own `_global`. The "about 330 members" are the FP32 `mixed_*` captures of session 31 (a child whose SWF version
is on the other side of the 6/7 line). They are two separate problems and the patch fixes both. The second one matters more in practice:
on origin/master such a child has a `LoadVars`, `Sound`, `MovieClipLoader`, `NetConnection` and `Date.prototype` without their members (section 3).

## 2. The six rows by cause

Differing lines (both sides of `diff`) against the FP32 golden (`output.txt`; `output.fp32.txt` for `argstest`), no-graphics.

### `global_proto_decls` (181 -> 0) and `global_proto_decls_delete` (66 -> 4)

Counts are for `global_proto_decls` on origin/master, by classifier (one changed line can count under two causes, so they do not sum to 181).

| Cause | Items | Mechanism and fix (line numbers: `action.c` of master `b1cb496b7` with the patch) |
|---|---|---|
| Missing member | 54 | Every broadcaster shared one `broadcastMessage`, and `clearTimeout` was not the `clearInterval` object, so whole sections were visited once instead of twice (or the reverse); `_listeners` had no own `constructor`; class prototypes had no own `constructor`. `installAsBroadcaster` :47501, `ensureGlobalInit` :54067 |
| Wrong attribute | 51 | `own` (36) follows from the identity errors above; READ_ONLY (13): the accessors of `MovieClip.prototype` and `XMLNode.prototype` ignore writes, `avm1NativeSlotWrite` :55094; DONT_ENUM (2): next row but one |
| Wrong order | 36 | same identity errors, plus `enableDebugConsole` missing from the generated table (`scripts/gen_avm1_native_table.py`) |
| Wrong type | 14 | `XML.prototype` is itself an `XMLNode`, so its node fields read null / "" / 1, not undefined: `avm1XmlProtoNode` :55069 |
| Extra member | 3 | `__constructor__` on `Number`, `String` and `Boolean` prototypes |
| Functions as `__proto__` | 0 | not a cause in these rows (it is the `observers` lead of session 31) |
| Other | 4 lines | a write of `nodeName` was ignored on ANY object with an own `nodeType` (:64226), now only on a real node |

### `argstest` (gnash)

| Cause | v6 | v7 | v8 | Fix |
|---|---|---|---|---|
| origin/master, total | 2057 | 2175 | 2288 | |
| prototypes and identity (table above) | 8 | 14 | 14 | |
| `new f()` where `f` is a native function without a `prototype`: FP32 gives an object with no `__proto__`; ours linked an empty prototype and listed all of `Object.prototype` | 1511 | 1611 | 1629 | `actionNewObject` :71262; `actionNewMethod` already did it |
| **`clearInterval` called through a variable leaves one `undefined` on the caller's stack**, which ends the enclosing `for..in`; and `new C()` where `C` holds `String`, `Number` or `Boolean` made a plain object | 430 | 455 | 470 | `timer.c` :874, `action.c` :71174 |
| a wrapper object's internal `value`, `valueOf_value` and `length` slots were listed | 14 | 14 | 14 | `avm1EnumHideMask` :21607 |
| `trace` called as a function value printed (only once the rows above let the loop reach it; 28 / 17 / 17 calls, the rest is diff alignment); FP32 prints nothing | 30 | 17 | 17 | `builtin_trace_func2` :6470 |
| **left** | 64 | 64 | 144 | section 4 |

The two bold ones are real bugs outside these tests: `var f = clearInterval; f(id)` corrupts the operand stack of the function that calls it.

### `global_instance_decls` (94 -> 65)

Fixed: `new` through a variable for `String`, `Number`, `Boolean` (16 lines with their internal slots); `textRenderer`, `flash.text.TextRenderer`
and an argument-less `flash.geom.Transform` give undefined (13).
**The time-zone line is line 687, `_global.Date, instance=[Sat Apr 4 00:00:00 GMT+0200 2020], type=[object]`.** It already matches: the row's `test.toml`
sets `mock_timezone = "CET-1CEST,..."` (session 30). It is not a reason for the row to fail.

## 3. The builder approach (second `_global`)

`ensureSecondaryGlobalInit` builds its `_global` from a short stub list. Instead of giving every builder per-global storage (session 31's price: a medium to large
slot), the patch **copies what the one set of builders has already made**. `ensureGlobalInit` always runs first, so every native object exists with the right
flags. `secondaryGlobalFill` (:55335) walks the FP32 table (`avm1_native_table.inc`) and, for each object the second `_global` lacks:

- a class (a function with a prototype) becomes a new function with a new prototype object, once per class (a map from first to second);
- methods, constants and singleton objects (`System`, `flash`, `Stage`) are shared, as `Math` and `Key` already were;
- only names in the table are copied, and a function a script defined (`swf_version != 0`) is not, so what the root movie added stays in its own `_global`.

Instances then have to land on the right prototype: `secRelinkInstance` (:55449) moves an instance made by class name, `nativeCtorPrototypeValue` (:19089) uses the
second class's own prototype, and `isBuiltinProto` (:18058) replaces six pointer comparisons with the first class's prototype.

**Measured against FP32** (session 31 captures, 1,801 members each; wrong = missing or different):

| Capture | origin/master | `Date` alone (most missing members) | full patch |
|---|---|---|---|
| SWF8 child, SWF6 root | 337 | 300 | **2** (`TextField.StyleSheet`, `TextField.prototype.replaceText`: the SWF6 root never builds them) |
| SWF6 child, SWF7 root | 327 | 290 | **0** |

**What a script sees.** `mk_differential.py` runs one 31-line script as a child of a root of its own version and as a child of the other group; the outputs should
be the same. Without the fill (rest of the patch on) 17 lines differ (SWF8 child): `LoadVars.decode`, `Sound.setVolume`, `Array.NUMERIC`, `Number.MAX_VALUE`,
`String.fromCharCode`, `MovieClipLoader.loadClip`, `SharedObject.getLocal`, `NetConnection.connect` are all undefined, and
`Date.prototype.x = ...` does not reach a `new Date()`. With it 3 differ, all of them wrong before too: a text field made in the child is not an instance of the child's
`TextField` (2 lines) and `NetStream.time` is undefined (1). There is no FP32 capture of this script yet (oracle request 1).

**Cost.** The fill runs once, when the first child of the other group loads; a movie that loads none never enters it.

| Movie | Instructions, origin/master | patched | Peak memory |
|---|---|---|---|
| ordinary (`avm1/as2_oop`, no child) | 6.147 M | 6.270 M (+2.0%, all in `ensureGlobalInit`: the attribute fixes of section 2) | 5.9 MB, unchanged |
| mixed (SWF6 root, SWF8 child) | 27.16 M | 30.57 M; the fill itself is 3.05 M (about 1 ms) | 8.0 MB, unchanged |

(callgrind instruction counts at -O2; peak resident memory, three runs each. The heap is not separately counted: the cost is below what resident memory resolves, about 0.1 MB.)

**Identity test** (`mk_identity.py`, 46 classes, one movie and both mixed pairs). For each class: the object a `for..in` finds is the one read by name;
`new X().__proto__.constructor` is `X`; `new X().__proto__` is `X.prototype`; a method taken from an instance is the prototype's.

- One movie, SWF8: all hold except where the class is built that way: `XML` and the two filters (`X.prototype` is an instance of the parent class, so
  `constructor` is `XMLNode` / `BitmapFilter`, as in `global_proto_decls`), `BitmapData()` without arguments is undefined, and `TextFormat.getTextExtent` is an own member.
- Mixed pairs: the same exceptions and, for an SWF6 child, `PrintJob`, `MovieClipLoader`, `ContextMenu`, `ContextMenuItem`, whose `constructor` is version-hidden
  (the FP32 capture reads undefined there too). On origin/master `TextFormat`, `TextField`, `XMLNode`, `Date`, `Color`, `Object`, `String`, `Number`, `Boolean`
  and `Function` failed as well.
- Every top-level class of a child differs from the root's. The `flash.*` classes and `System.Product` are shared when both movies have them; whether FP32 shares them is unknown (oracle request 1).

## 4. What keeps each row from flipping

| Row | Left | Completion mechanism |
|---|---|---|
| `global_proto_decls_delete` | 2 lines `System.capabilities.manufacturer` position; 2 lines `Warning: 'i' has no property 'prototype'` | First pair: ACCEPTED (host-dependent, `ACCEPTED_DIFFS.md` Category 15). Second pair: the golden was recorded with warnings on. A golden from a Linux capture without `--log-warnings` would match exactly: **flash_fixes candidate** (`v15.lnx.r2/r3` captures already agree with us on the first pair) |
| `argstest-v6/v7/v8` | the same `manufacturer` pair, `_global.o` visited once more by a Flash stack quirk after `new Number()`, then instance details (`TextField` 24-26 lines, `TextFormat` 16-18, SWF8 filters 6 each and `FileReference` 20) | cannot reach zero while the host pair stands. The instance details are those of the next row |
| `global_instance_decls` | 65 lines: `FileReference(List)` own members (12), `TextFormat` order and flags (14), filter `distance` / `divisor` / `bias` accept a string (12), `XMLNode()` without arguments (6), `Color(undefined)` and `NetConnection` own members (8), `Product` (3), `_listeners` listed on `MovieClipLoader` and `TextField` (2), `StageCapture`, `LoadVars` and `Date` list inherited names (5), `Configuration` text (2), `XMLSocket.timeout` (1), trailing blank (1), `Button.tabIndex` (2: **sibling `w1-avm1-captured-rules`**) | each is a one-constructor rule with its FP32 value in the golden; about 40 lines of code. It is already `ruffle_matched`, so finishing it only turns that into a bare pass |

## 5. Gate

391 tests: the version-gating and cross-version fixtures of `regression/`, `avm1/native_objects*`, `avm1/globals*`, all 243 of gnash `actionscript.all`, and the ordinary
movies. origin/master `da00181c` against the patch on the same commit; statuses and saved output both compared.

| Mode | Paired | Regressions | Status changes | Outputs changed |
|---|---|---|---|---|
| graphics | 391 of 391 | 0 | `global_proto_decls` -> `pass`; `global_proto_decls_delete` -> `ruffle_matched` | those two, `global_instance_decls`, `argstest-v6/v7/v8` |
| no-graphics | 391 of 391 | 0 | the same two | the same six |

**The gate caught nine regressions in earlier versions of this patch**, all pass -> fail, all from the attribute fixes and not from the builder. All nine pass on the final source:

- gnash `Key-v6/v7/v8` and `Mouse-v6/v7/v8`: `X._listeners instanceof Array` was false, because an array with own members lost its implicit `Array.prototype` chain.
- gnash `Function-v6/v7/v8`: `a = 4; a.__constructor__` was undefined. The patch removes `__constructor__` from the three prototypes (FP32 has none there); the box of a primitive owns it instead.

**Base.** The delivered patch is rebased onto master `b1cb496b7` and applies there with `git apply`. The version measured above did not (`action.c` had moved); `git apply --3way` merged it
without a conflict. Checked again on the new base: 145 movies (no-graphics, `-O0`; the list is described below), `b1cb496b7` without and with the patch.
The same six rows change, in the same way, and nothing else; those six outputs are byte-identical to the ones of the full gate. The mixed captures (2 and 0 wrong members), the identity test and the differential script were also rerun there, with the same results.
The full gate was not repeated on `b1cb496b7`, and graphics was not run there. The start-up costs in section 3 were measured before the last two small fixes and not repeated.

### Did any row lose lines because `trace` called through a variable prints nothing?

**No row lost a line.** How it was checked:

- Gate: the only outputs that changed are the six target rows, and origin/master prints no line from this function in any of them.
- Who calls it: the patched function was instrumented to log each call, and run on 145 movies: the six target rows, the rows that name `trace` as a string, and all 122 movies outside the
  gate that contain both `ASSetPropFlags` and `_global` (what it takes to unhide `trace` for a `for..in`; the four `argstest` movies are in that class, so the filter finds the known case).
  Only `argstest-v6` (28 calls), `-v7` (17) and `-v8` (17) call it.
- In those three, FP32 calls `_global.trace` too and prints nothing (`output.fp32.txt`, "testing _global.trace(function)"). origin/master never reached that member, because its loop ended early,
  so it had nothing to lose. With the old printing function the patch would have added those 28 / 17 / 17 lines, all wrong.
- By name: of 3,146 local SWF files (`avm1`, gnash, shumway, the small suites, `regression`), only `avm1/bitmap_filters`, `avm1/xml_idmap` and the five `avm1_version_gating_presence_swf*` hold the string `trace`; all are in the gate, unchanged.

Not covered: `avm2` and `from_avmplus` were not scanned, nor a movie that builds the name at run time without those two strings.

## 6. Not done, and risks for wave 2

- `_global.trace` as a function value is now silent. The evidence is the three FP32 `argstest` goldens (section 5); `ASnative(100, 4)` is unchanged.
- An SWF6 root builds no `TextField.StyleSheet` or `replaceText`, so an SWF8 child of it has neither. Same open item as session 31 section 8.
- A script that replaces a native method on the root before the child loads: the child then lacks that method, instead of having the native one.
- `actionNewMethod` (`new (expr)()`, `new a.B()`) does not use `secRelinkInstance`; the identity test covers it only through `flash.*` and `System.Product`.

## 7. New unclaimed leads

- A text field created by a movie of the other version group gets the first `_global`'s `TextField.prototype` (`initTextFieldPrototype`, `createTextField`): `t instanceof TextField` is false in that movie.
- `NetStream.time` is undefined in such a movie: the lazy members do not reach the second class's prototype.
- `new Color` for the first time overwrites a script's own `Color.prototype.getRGB` (`initColorPrototype` installs the real methods late).

## LOCAL ORACLE REQUESTS

1. `w1-global-builders-fixtures/`: `other_v8`, `other_v6`, `same_v8`, `same_v6`, `identity_v8`, `identity_v6root_v8child`, `identity_v8root_v6child` (trace, one capture each; rebuild the SWFs first, see the top of this report).
   They decide whether a child's classes are all separate from the root's, `flash.*` included, and whether the differential script prints the same in both groups. `ours.txt` in each folder is the patched output.
2. `avm1/global_proto_decls_delete/test.swf`, FP32 Linux, without `--log-warnings`, one capture: the replacement golden for section 4.
