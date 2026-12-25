# w1-avm1-target-paths: AVM1 target paths and SWF 4 `setProperty` (s32, implementation)

**New files** (none is a source file or a fixture):
- `SWFRecompDocs/plans/session32-fanout-reports/w1-avm1-target-paths-report.md`, `w1-avm1-target-paths.patch`
- `SWFRecompDocs/plans/session32-fanout-reports/w1-avm1-target-paths-probes/`: `make_probes.py`, `path_probe_swf6/test.toml`,
  `scale_probe_swf4/test.toml` (for the oracle requests below). **The two `test.swf` files are NOT on the branch**: `*.swf` is gitignored there and the rules forbid
  `git add -f`. Run `python3 SWFRecompDocs/plans/session32-fanout-reports/w1-avm1-target-paths-probes/make_probes.py` from the repo root to build them; I checked that it
  rebuilds both byte for byte (5,436 and 2,947 bytes)

**Edited outside the patch:** `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at EOF, one "Landed" note in the SWF4 `setProperty` entry). Take it from the branch.

## Verdict: GO, 3 rows flip

| test | clean `da00181c6` | patch, no-graphics | patch, graphics |
|---|---|---|---|
| `avm1/target_paths/swf5` | `ruffle_matched` | pass | pass |
| `avm1/target_paths/swf6` | `ruffle_matched` | pass | pass |
| `avm1/set_property_values/swf4` | `output_mismatch` | pass | pass |
| `avm1/target_paths/swf4` (guard) | pass | pass | pass |

The s28 price ("L, NO-GO", 84 lines) is refuted. By content the two `target_paths` rows are 116 path blocks, and the misses were 36 debug lines
with one trigger plus five small rules.

## Flash's path grammar (from the three goldens)

`getProperty` and `SetTarget` agree on all 116 paths in every version. `eval` (GetVariable) differs.

| element | SWF 4 `getProperty` / `SetTarget` | SWF 5, 6 `getProperty` / `SetTarget` | SWF 5, 6 `eval` |
|---|---|---|---|
| `/` | separator; at the start: root | same | same; a path without `:` or `.` is a clip path |
| `:` | not a separator | separator, any number before a name | the last `:` or `.` splits target from variable, also after a `/` |
| `.` | not a separator | separator until the first `/` | same for the target part; before the first `/` or not, the last one splits |
| `..` | parent; above the root fails | same, and `..:` too | parent inside the target part only |
| `//`, empty name | fails | fails | undefined |
| `/` at the end | ignored | ignored, also after `:` (**new**) | ignored in a clip path |
| `:var` with nothing before it | fails | the `:` is skipped | undefined |
| `_root` | plain name | keyword at any position | same |
| `_parent` | not in the test | not in the test | not in the test |
| `_level0`, `_flash0` | first name only, digits read leniently | any position | any position between separators, and right after the first `/` (**new**) |
| dots after a level name (`_level0..`) | part of the name | part of the name (**new**) | same; an empty variable name after them is undefined |
| `this` | plain name | plain name: `getProperty("this", _x)` is undefined (**new**) | keyword |
| name of a variable | fails | fails; string, number, boolean also print the debug line (**new**) | its value |
| variable of the target clip | `target:var` only | n/a | the clip's own only: `a:root_var` is undefined (**new**) |

## What each rule explains (rows are block numbers in the golden, from 0)

| rule | blocks | owner |
|---|---|---|
| A primitive met on the path prints `Parameters of primitive types are no longer coerced...` once per `getProperty` / `SetTarget` | 23-30, 40, 51, 53, 55 (12 blocks x 3 = 36 lines) | `resolveObjectPathToMC`, `tracePathHitPrimitive`, `settargetBareNameIsPrimitive` |
| A clip does not see the root's variables through `clip:var` | 31-35, 46-50 | `actionGetVariableImpl` (two fallbacks now root only) |
| `/_level0`, `/_flash0`, `/_level0/a` in `eval` | 69, 95, 98 | `actionGetVariableImpl` |
| `this` is no path name for `getProperty` | 90, 91 | `actionGetProperty` |
| Dots stay with the level name; `:/` at the end | 100-101, 103-115 | `pathNameLength`, `isTargetPathStructurallyValid`, `resolveFlashPathToMC`, `resolveObjectPathToMC` |

**The debug line.** The trigger is one condition: a step of the path yields a string, number or boolean. Undefined and objects print nothing (`/:obj_var` is
silent). There is no runtime switch to put it under: `log_warnings` is a filter in `verify_output.py` for `Warning:` lines only, and the existing
`delete` arm prints this same text unconditionally. I did the same. FP32 also prints it for `eval` paths (`getvariable-v6..8`, `path_format_test` captures), but the
goldens of those four rows lack the line, so `eval` stays silent.

**Found by the gate:** `avm1/path_string` has a clip `clip1` and a root string variable `clip1`. `resolveObjectPathToMC` looked at members before
children and saw the string. It is child-first now (`pathStepOnClip`), as Flash is, and `clip::` fails there as it already did in `resolveFlashPathToMC`.

## SWF 4 `setProperty` (294 blocks, all match)

| rule | evidence |
|---|---|
| A string must be a whole number; otherwise the property keeps its value | `"10x"`, `"z10"`, `""` on every numeric property, `_focusrect`, `_soundbuftime`, `_highquality` |
| An object value: numeric property unchanged plus `Warning: Object is not a function`; `_name` becomes `""`; `valueOf` / `toString` never run | third read of every block |
| The warning stops at 100: line 101 is `Warning: Reached warning limit of 100` | `_alpha, ""` |
| `_xscale` / `_yscale` are read from the 16.16 matrix, as a length | 2 reads 1310/65536, -5 reads +4.998779296875 |
| `_rotation` reads 90 while the x axis is (0, 0) | all 21 `_rotation` blocks run with `_xscale` = 0 |

The "store 0" trade was not taken: `swf4opcode` still passes, and `set_property_values/swf5-7` are unchanged.

Functions touched: `mcReadScaleRotation`, `spvCoerceToF64`, `actionSetProperty`; new `mcReadScaleRotationSwf4`, `swf4SetPropertyObjectValue`, `avm1WarnObjectNotFunction`.

## Functions touched for the path rules (for the browser-arm port)

`isTargetPathStructurallyValid`, `resolveFlashPathToMC`, `resolveObjectPathToMC`, `actionGetVariableImpl`, `actionGetProperty`, `actionSetTarget`; new
`pathNameLength`, `pathNameIsLevel`, `tracePathHitPrimitive`, `pathStepOnClip`, `settargetBareNameIsPrimitive`. `resolveSlashPathToMCImpl`, `actionSetVariable` and `actionGetMember`
did not need a change (`actionSetVariable` picks up the dots rule through the validator). No `#ifdef` was added, moved or removed. The second root-only
fallback sits in the existing `NO_GRAPHICS || OFFSCREEN_RENDER` arm of `actionGetVariableImpl`; the browser arm walks the path there and never had that fallback.

## Cost of a variable read

A plain read never reaches the path code, before or after: the name is scanned for `/`, `:` and `.` as it was, and nothing was added to that branch.
Measured on an SWF6 loop (best user time of 9 interleaved runs, no-graphics build, two other jobs on the box; the push and pop around the read cost 23-26 ns of each figure):

| read | reads per run | base | patch |
|---|---|---|---|
| `v` | 3,000,000 | 99 ns | 101 ns |
| `a.w` | 600,000 | 195 ns | 216 ns |
| `/a:w` | 600,000 | 233 ns | 221 ns |
| `getProperty("a", _x)` | 600,000 | 123 ns | 120 ns |

`v`, `/a:w` and `getProperty` are inside the noise (the empty loop itself moved by 3 ns). `a.w` may be up to 20 ns slower: the target name goes through one more
check for `..`. No path without a separator pays that.

## Gate

Final patch, own box, Ruffle mirrors at upstream `8ac301c93`. Every row passes, so every trace equals its golden; no base leg was needed for them.

| set | rows | no-graphics | graphics |
|---|---|---|---|
| Brief's list: names with path, target, eval, tell_target, set_prop, slash, level, this, variable, clone, duplicate; gnash `misc-swfc.all`, `misc-swfmill.all`, `MovieClip-*`, `targetPath-*`, `getvariable-*`, `delete-*`, `with-*`; 44 `regression/avm1*` fixtures | 196 | 196 pass | 196 pass |
| All 16 SWF 4 rows, `getproperty*`, `stage_object_properties*`, gnash `Sound-v5..8`, `matrix_test`, `opcode_guard_test` and similar (those not in the first set) | 37 | 37 pass | 37 pass |
| Render canary: the 57 AVM1 members of the standing set, md5 before and after | 80 renders | | 80 identical, 0 differ |

- The other canary members are AVM2, or are in suites I did not download; the patch touches AVM1 code only.
- The `__fpN` variant rows were not run one by one. Their bare rows are byte-identical to the goldens, and nothing here reads the player version.
- **Watch on CI:** the debug line is new output for `getProperty` / `SetTarget` on a string, number or boolean. A row outside this gate that does that would show one extra
  `Parameters of primitive types...` line. I know of none.
- **Master moved while I worked.** The patch is the diff against `da00181c6`, and every result above is on that base. It also applies to `b91f8341` without conflicts
  (offsets only). On `b91f8341` + patch I ran 69 rows of the gate, no-graphics: 69 pass, including the four headline rows, `set_property_values/swf5-7`, `path_string`,
  gnash `MovieClip-*`, `targetPath-*`, `getvariable-*`, `delete-*`. The other gate rows, graphics mode and the canary were not repeated there.
- No new fixture: all rules are covered by the three corpus goldens, which are FP32. No recompiler change, so `--recompile` was not needed.

## Expected-flip ledger

| axis | row | from | to |
|---|---|---|---|
| trace, graphics and no-graphics | `avm1/target_paths/swf5` | ruffle_matched | pass |
| trace, graphics and no-graphics | `avm1/target_paths/swf6` | ruffle_matched | pass |
| trace, graphics and no-graphics | `avm1/set_property_values/swf4` | output_mismatch | pass |
| pixels | none | | |

Priced losses: none. AVM1 runtime only, no recompiler change: `categories=all` is enough.

## Not finished, with the completion mechanism

- **The debug line for `eval` paths**: needs `flash_fixes` entries for `getvariable-v6`, `-v7`, `-v8` and `path_format_test` (captures: s28 `trace-provenance/*.r1.txt`), then
  call `tracePathHitPrimitive` from `actionGetVariableImpl`. Zero flips; it only makes four passing rows more exact.
- **SWF 4 `_rotation` of a clip with a non-zero scale**, and SWF 4 number strings with spaces, signs or exponents: probe 2 below.

## New unclaimed leads

- `bitmapdata_custom_rectangle`: FP32 prints the same debug line for a primitive passed as a rectangle (s31 `new-rows-fp32/verdicts.txt`). Same text, another trigger.
- `actionSetProperty` still resolves its target with `getMovieClipByTarget` and `getMovieClipByRelativeName`, not with the resolver of `getProperty`. From reading the code, paths such as
  `a/child` or `a:child` do not reach a clip there; I did not measure it. Probe 1 sets through each path, but does not trace the result.

## LOCAL ORACLE REQUESTS

1. FLASH: `w1-avm1-target-paths-probes/path_probe_swf6`, trace, 1 frame, direct. Compare `getProperty`, `eval`, `tellTarget` on 28 paths the corpus does not have
   (`a.s.t`, `_level0..a`, `this.a`, `a/_flash0/a`, `_level1`, ...).
2. FLASH: `w1-avm1-target-paths-probes/scale_probe_swf4`, trace, 1 frame, direct, `--log-warnings`. Compare `_rotation` and the scales after rotated and negative scales, and which strings are numbers.
