# w2-avm1-paths: target paths, `setProperty` targets, and wrappers that call `ASnative` (s32 wave 2, implementation)

**New files**
- Fixtures (in the patch): `ruffle-tests/tests/swfs/regression/avm1_target_path_rules/` and `ruffle-tests/tests/swfs/regression/avm1_swf4_scale/`, each with `create_test_swf.py`, `test.swf`, `test.toml`, `output.txt`
- `SWFRecompDocs/plans/session32-fanout-reports/`: this report, `w2-avm1-paths.patch`, `w2-avm1-paths-eval-line.patch` (step 2, **not** applied on the branch),
  `w2-avm1-paths-probes/make_probes.py` (builds the oracle requests at the end)
- No new source file. The only source file edited is `SWFModernRuntime/src/actionmodern/action.c`. No recompiler change.

**Edited outside the patch; take them from the branch:** `ruffle-tests/tests/swfs/regression/README.md` (2 lines) and `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at EOF).

## Verdicts

| item | verdict |
|---|---|
| 1. Path and scale probes | **GO.** Paths: 12 of 28 differed from Flash, now 4, and those 4 lack only the `eval` debug line (item 3). SWF 4: 35 of 60 lines differed, now 11. Every scale and number string matches; the 11 are `_rotation` reads, off by at most 8/65536 degree. Two fixtures. |
| 2. `setProperty` targets | **GO.** `a/child` and `a:child` did not reach the clip. One resolver now serves `getProperty` and `setProperty`. |
| 3. The debug line on `eval` paths | **Rule found, patch ready, not applied.** The line does not depend on a player setting. Printing it needs golden fixes for four rows first. |
| 4. `asnative_instrument` | **GO.** Our output is byte-equal to the FP32 Linux capture. The row passes once a golden fix lands; until then it stays `ruffle_matched`, so CI will show no move. |
| 5a. `external_interface_monkeypatch` | **GO, flips to pass.** Replaces the NO-GO (L) in `NO_GO_REGISTER.md`. |
| 5b. `globals_monkeypatch` | **One rule fixed, no flip.** 146 golden lines missing before, 104 now. The rest is priced below. |

## Before and after (same box)

Before = clean `origin/master` `f774a5165`. The verdicts are the same in no-graphics and graphics. The before legs and the no-graphics after leg were compiled at `-O0`, the graphics after leg at the default `-O2`.

| test | before | after |
|---|---|---|
| `avm1/external_interface_monkeypatch` | output_mismatch (96 of 139 golden lines missing) | **pass** |
| `avm1/asnative_instrument` | ruffle_matched (131 of 173 golden lines missing) | ruffle_matched (2 missing; equal to the FP32 Linux capture) |
| `avm1/globals_monkeypatch` | output_mismatch (146 of 306 missing) | output_mismatch (104 missing) |
| `regression/avm1_target_path_rules` (new) | output_mismatch | **pass** |
| `regression/avm1_swf4_scale` (new) | output_mismatch | **pass** |
| gnash `getvariable-v5`, `-v6`, `-v7`, `-v8`, `path_format_test` | pass | pass |
| `avm1/target_paths/swf4`, `swf5`, `swf6` | pass | pass |
| `avm1/set_property_values/swf4` to `swf7` | pass | pass |
| `avm1/path_string`, `external_interface` | pass | pass |

## 1. The probes

Path probe, by rule. "Checked on" are paths I did not use to form the rule.

| rule | formed from | checked on |
|---|---|---|
| `getProperty`, `setProperty` and `SetTarget` take `this` as a plain name at every position, so no clip is found | `this.a` | `this/a`, `this:a`, `/this/a`, `a.this`, `_root.this` |
| `:/` at the end names a clip only right after a level name | `a:/` | `_level0:/`, `a:/child` |
| `eval` takes a level name after any `/`, not only the first | `a/_flash0/a` | `/_flash0:root_var`, `/_level0/a/child` |
| `setProperty` prints the debug line where `getProperty` does | `a.s` | `a.s.t`, `a:s:t`, `a/s`, `a.s.`, `/_flash0:root_var` |
| An empty variable name (`a.s.`) is undefined | `a.s.` | none: one path only |
| A primitive on the path prints the debug line in `eval` too (step 2) | `a.s.t`, `a/s`, `a.s.` | `a:s:t` |

This is weaker than a blind hold-out: the capture has all 28 paths in one file, and I had seen the whole diff before I wrote the rules.

SWF 4 reads `_xscale`, `_yscale` and `_rotation` from the clip's 16.16 matrix each time, and a write rebuilds one axis and keeps the other as the matrix has it.
All scale readings and all number strings match. The 11 `_rotation` reads that differ are the ones that are not a multiple of 45 degrees. I tried `atan2` in double and
float, CORDIC, tables with interpolation, polynomials and inverse tables; none gives all 11. They are left out of the fixture and stated in its README line.

Both fixtures use the capture's own blocks, but their movies are rebuilt without the open cases, so the exact SWF files were not run in Flash.

## 2. `setProperty`

Measured with `set_property_reach_swf4` and `_swf6` (16 paths; each sets `_x` and then reads the child, the clip and the root):

| | paths whose result changed | now reach a clip | no longer reach one |
|---|---|---|---|
| SWF 6 | 10 of 16 | `a/child`, `a:child`, `/a:child`, `a/child/`, `_level0/a/child`, `_level0:a:child`, `a/`, `a:`, `a/../a`, `A/CHILD` | none |
| SWF 4 | 9 of 16 | `a/child`, `a/child/`, `_level0/a/child`, `_level0:a:child` (sets the root), `a/`, `a/../a`, `A/CHILD` | `a.child`, `_root.a.child` (`.` is not a separator in SWF 4) |

The path fixture checks `setProperty` against Flash for SWF 6. The SWF 4 results follow from sharing `getProperty`'s resolver, which the goldens cover; `setProperty` itself on
those SWF 4 paths has no capture (request 1). `actionSetProperty` and `actionGetProperty` both call `resolvePropertyTarget`.

## 3. When Flash prints `Parameters of primitive types are no longer coerced...`

- **Always, in a debug player with default settings.** It is not under `ErrorReportingEnable`: captures without a single `Warning:` line contain it
  (`ruffle-tests/policy/captures/reports/path_format_test.logwarn.txt` and the s28 captures). A release player prints no trace at all.
- **Trigger for `eval`**: the target part of the path yields a string, number or boolean. For a pure slash path the whole path is the target.
- **How often**: once in SWF 6, twice in SWF 7 and 8 for the one captured slash path (`/mc/mc/mem`). That "twice" rests on a single path.
- **Why the four goldens lack it**: the gnash `getvariable` ones are graded against `output.fp10.txt`, an older player. `path_format_test`'s golden is a Flash 32 one by its
  `test.toml`, and why it lacks the line is not known; its FP32 capture has it.
- **What a golden fix needs**: `flash_fixes` entries that add the line, from the captures in `SWFRecomp-CC-history:SWFRecompDocs/plans/session28-fanout-reports/trace-provenance/`:

| row | lines to add | capture |
|---|---|---|
| gnash `getvariable-v6` | 1, before `getvariable.as:195` | `from_gnash__actionscript.all__getvariable-v6.r1.txt` |
| gnash `getvariable-v7`, `-v8` | 2 each, before `getvariable.as:195` | `...getvariable-v7.r1.txt`, `-v8.r1.txt` |
| gnash `path_format_test` | 1, before `path_format_test.c:296` | `from_gnash__misc-ming.all__path_format_test.r1.txt` |

**Step 2 patch** (`w2-avm1-paths-eval-line.patch`, applies on top of the main one): prints the line and adds `regression/avm1_eval_path_primitive`. With it all 28 probe
paths and all four rows equal their FP32 captures exactly, so without the golden fixes those four passing rows would be lost. **Land it only together with the four entries.**
It edits `actionGetVariableImpl` in three more places. I ran it on those rows, `getvariable-v5` and the three path fixtures only, at `-O0`; it has had no wider gate.

## 4. `asnative_instrument`

Flash's `NetConnection`, `NetStream`, `Camera`, `Microphone`, `SharedObject`, `FileReference`, `System.Product` and `RemoteLSOUsage` functions are scripts that call `ASnative` each time.
Ours are native, and now check on each call whether the script has replaced `ASnative`; if so they go through it (`asnativeCall` and the `ASN_METHOD` wrappers). Nothing changes while it is not replaced.

The Linux capture exists: `trace-provenance/avm1__asnative_instrument.r1.txt`. Our output equals it byte for byte. The golden is from Windows and differs in lines 78 and 86 only, where
`Camera.get()` and `Microphone.get()` give an object. **Proposed `flash_fixes` entry:** set both lines to `---> null (null)` from that capture. This needs the maintainer's say, because
`NO_GO_REGISTER.md` keeps this row as platform-split.

## 5. The monkeypatch rows

**`external_interface_monkeypatch`: passes.** Two causes.
- `flash.external.ExternalInterface` is a script class in Flash, and its functions call each other by name through the global. If the script replaces the class, our natives now do the same
  (`eiHelper`, `eiScriptCall`, `eiScriptAddCallback`). `_toJS`, `_arrayToJS`, `_objectToJS` and `_callIn` were stubs and now work in every case.
- `f.apply()` and `f.call()` left the caller's local variables visible to `f`. From SWF 6 a script function called this way sees only its own scope.

**`globals_monkeypatch`: sorted by cause.**

| cause | golden lines | state |
|---|---|---|
| Natives that answer a Point, Rectangle or Matrix built the script's class, but read `flash.geom.X` without running its getters | 14 blocks of 3 lines | **fixed** (`geomMember`) |
| `{}`, `[]` and function literals are made through the current `_global.Object`, `Array`, `Function`, also when the prototype is not an object | 3-54 | open: every literal would look up a global. Needs a flag set when one of the three is replaced |
| `scrollRect`, `scale9Grid`, `transform.matrix`, filters, `TextFormat`, `SharedObject`, XML children are built natively | most of 74-268 | open: about 20 constructors would go through a look-up like `geomClass` |
| Clips, buttons, text fields and videos on the timeline are made by the replaced classes | 62-73 | open: placement would have to run script constructors |
| `FileReference` lists and dates | 269-306 | open: needs a host dialog; the FP32 Linux capture has no such lines |

Completion: the four open causes together; no subset flips the row. I would keep the register's NO-GO.

## Edited ranges in the functions the local session is porting

Line numbers of `action.c` on this branch. None is under a browser-only `#ifdef`. `resolveSlashPathToMCImpl` and `actionSetVariable` are **not edited**.

| function | lines | what |
|---|---|---|
| `actionGetVariableImpl` | 56766-56767 | slash path with a variable: try a level name after `/` |
| `actionGetVariableImpl` | 56959-56960 | pure slash path: the same helper replaces an inline copy |
| `actionGetVariableImpl` | 57187-57193 | an empty variable name after a target is undefined |

Shared helpers near them: `targetPathNeverNames` (25571-25595), `resolveSlashPathFromLevel` (25889-25908), `resolvePropertyTarget` (60055-60077). The browser arms may call all three.
Siblings: `w2-global-instances` also edits `ensureGlobalInit` (mine: 54922-54940 and 55057) and `w2-avm1-media` edits NetStream (mine: only the wrappers put over its functions at install time).

## Regression suite, gates and canary

| run | mode, level | result |
|---|---|---|
| **Render canary**: every AVM1 member of the standing list that is installed here (115 tests, 157 pictures), before against after | graphics, `-O0` both legs | **157 identical by md5, 0 differ, no trace or image status change** |
| **`regression`**: 59 AVM1 rows on closures, `call`, ExternalInterface, natives, versions, paths, scale | graphics, `-O0` | 59 pass |
| `avm1`: 86 more rows on paths, scope, SWF 4, calls | graphics, `-O0` | 86 pass |
| `from_gnash`: 75 rows | graphics, `-O0` | 72 pass on trace and pixels; `Inheritance-v6`, `-v8` ruffle_matched and `Video-EmbedSquareTest` fails its image, all three the same on clean master |
| `avm1`: 155 rows on ExternalInterface, ASnative users, functions, geometry, plus the 7 `netconnection_deserialize_amf0` subtests | no-graphics, `-O0` | pass, except `asnative_instrument`, `globals_monkeypatch` (above) and `global_proto_decls`, `global_proto_decls_delete`, which fail on clean master too |

- The 155-row run was made before the last edit (`geomMember`). After it I ran the geometry rows again (`matrix`, `point`, `rectangle`, `bitmapdata_custom_rectangle`, gnash `Matrix`, `Point`, `Rectangle`, `Transform` `-v6` and `-v8`).
- `-O0` is for time: `action.c` takes 35 to 50 s per test at `-O2`. Only the headline rows were run at `-O2`; CI does the rest.
- AVM2 members of the canary were not run: the patch is in AVM1 code only.
- **On newer master too.** The branch is on `f774a5165`; master moved to `e59feaf2` while I worked (NetStream, native prototypes, the browser path port). Both patches apply there without
  conflict (the step 2 patch was checked without its `regression/README.md` line). With the main patch on `e59feaf2`, every headline row gives the verdict of the table above in no-graphics, and gnash `NetStream-v6`, `-v8`, `NetConnection-v6`,
  `ASnative-v8`, `Camera-v8`, `System-v8` pass. In graphics I ran the two `avm1` rows of the ledger, the two fixtures and `netconnection_send_remote` there. The canary and the wide gates were not repeated.

## Expected-flip ledger

| axis | row | from | to |
|---|---|---|---|
| trace, graphics and no-graphics | `avm1/external_interface_monkeypatch` | output_mismatch | pass |
| trace, graphics and no-graphics | `avm1/asnative_instrument` | ruffle_matched | ruffle_matched, no move (pass once its `flash_fixes` entry lands) |
| trace, graphics and no-graphics | `regression/avm1_target_path_rules`, `regression/avm1_swf4_scale` | new | pass |
| trace | `avm1/globals_monkeypatch` | output_mismatch | output_mismatch, 42 more lines right |
| pixels | none | | |

Priced losses: none. AVM1 runtime only, so `categories=all` is enough.

## Not finished, with the completion mechanism

- **The debug line for `eval`**: add the four `flash_fixes` entries, apply `w2-avm1-paths-eval-line.patch`, then run a path gate on it.
- **`asnative_instrument` pass**: the two-line `flash_fixes` entry above.
- **SWF 4 `_rotation` at other angles**: request 3 gives 130 samples of Flash's arctangent, enough to test a table or CORDIC form.
- **`globals_monkeypatch`**: the four open causes in section 5.

## New unclaimed leads

- `setMask`, `startDrag` and `Selection.setFocus` still find a string target with `getMovieClipByTarget` and `getMovieClipByRelativeName` (`action.c` 89058, 90180, 91877). Not measured. `resolvePropertyTarget` could replace them.
- A script function called as an object's method still sees the caller's local variables; only `call` and `apply` are fixed here. The fix is the same `CF_RESET_SCOPE` frame at the object-method call.
- `bitmapdata_custom_rectangle`: Flash prints the same debug line for a primitive passed as a rectangle.
- `System.Product.launch()` answers true in ours; the FP32 Linux capture has false when it goes through `ASnative`. gnash expects true.
- `ExternalInterface._addCallback`, `_initJS`, `_objectID`, `_evalJS` and `_callOut` are still stubs.
- `global_proto_decls` and `_delete` fail on clean master from `System.useCodepage` / `exactSettings` flags (READ_ONLY) and an extra or missing `constructor` line.

## LOCAL ORACLE REQUESTS

Build all with `python3 SWFRecompDocs/plans/session32-fanout-reports/w2-avm1-paths-probes/make_probes.py` from the repo root. One frame each, trace only, played directly. The SWFs are not on the branch.

1. FLASH: `set_property_reach_swf4`, `set_property_reach_swf6`. Which clip `setProperty` reaches on 16 paths. It settles the SWF 4 half of item 2.
2. FLASH: `eval_primitive_swf6`, `eval_primitive_swf8`. On which of 18 `eval` paths the debug line appears, and whether it is printed twice from SWF 7.
3. FLASH: `swf4_rotation_scan`. `_rotation` read back at 0 to 90 degrees and at 39 steps of 0.05.
