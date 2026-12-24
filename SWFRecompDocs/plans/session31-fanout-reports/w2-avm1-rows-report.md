# w2-avm1-rows: AVM1 rows with Flash goldens (session 31, wave 2)

Measured against SWFRecomp-CC master `dcdf7534`; the patch applies to `5e78b6b3`, merged into this branch at the end. Upstream Ruffle `05ed8059a` (clone HEAD and `ruffle_commit.txt` of the downloaded
corpus are the same). All 11 headline rows are done, plus one new fixture.

**Grade with `categories=full`:** the patch changes recompiler emission and AVM2 runtime files.

**New files:** `ruffle-tests/tests/swfs/regression/avm1_flash_misc_capture/{M.as,test.swf,test.toml,output.txt}`. The patch is made with
`git diff --binary`, so it carries `test.swf`; the file is on this branch too. No new `.c` or `.h` file.

**Patch scope:** the patch also carries `ruffle-tests/ignored_tests.txt`, `ruffle-tests/tests/swfs/avm2/ignored_tests.txt`,
`ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at EOF) and `ruffle-tests/tests/swfs/regression/README.md`.

## Verdicts and expected flips

Both legs: `--mode=graphics`, default `-O2`, same box. Before = clean `dcdf7534`; the new fixture did not exist there.

| # | Row | Before | After | Effective |
|---|---|---|---|---|
| 1 | `avm1/jump_to_unknown_tag` | mismatch | pass | +1 |
| 1 | `avm1/jump_to_header` | ruffle_matched | pass | 0 |
| 2 | `avm1/sandbox_type_remote` | mismatch (ignored) | pass | +1 |
| 2 | `avm2/sandbox_type_remote` | mismatch (ignored) | pass | +1 |
| 3 | `from_gnash/misc-mtasc.all/levels` | ruffle_matched | pass | 0 |
| 4 | `from_gnash/actionscript.all/Transform-v8` | ruffle_matched | pass | 0 |
| 5 | `from_gnash/actionscript.all/BitmapData-v8` | ruffle_matched | pass | 0 |
| 5 | `from_gnash/misc-ming.all/loading/LoadBitmapTest` | ruffle_matched | pass | 0 |
| 5 | `from_gnash/misc-ming.all/masks_test` | ruffle_matched | pass | 0 |
| 5 | `from_gnash/misc-ming.all/DrawingApiTest` | ruffle_matched | pass | 0 |
| 6 | `regression/avm1_flash_misc_capture` (new) | - | pass | +1 row |
| 7 | `regression/avm1_hittest_hairline` | mismatch | pass | +1 |

## EXPECTED-FLIP LEDGER

- **Trace:** exactly the 12 rows above, all to `pass`. The two `sandbox_type_remote` rows also leave the ignore lists.
- **Variant rows:** no change. `Transform-v8__fp9` stays ruffle_matched and `LoadBitmapTest__fp9` stays mismatch, on both legs. Their one
  remaining line is Flash Player 9 behaviour that differs from the canonical golden (multipliers past int32 wrap there; `near(f, 85, 85)`).
- **Pixels:** no status change. `avm1/bitmapdata_applyfilter_colormatrix` moves by 1 level, onto its golden.
- **pass -> fail:** none expected.

## Mechanisms

**1. Jumps out of a DoAction body.** Flash keeps executing the bytes the branch lands on, wherever they are in the file, until an End action.
The recompiler emitted a `goto` to a label that did not exist. Each such target is now parsed from the whole file buffer and emitted
as its own function, `script_jump_N`, which the branch calls and returns from. `action.cpp` `jumpLeavesBody` / `outOfBodyJumpFunc`, `swf.cpp`
`emitOutOfBodyJumps`. A sprite's DoAction body is now parsed from a bounded copy with an End action, as the root's was.
Limits: only the main body of root and sprite DoActions (not function or `with` bodies, clip actions or init actions); at most
1024 targets; two fragments that jump to each other nest C calls.

**2. `sandboxType` per calling movie.** AVM1: a getter on `System.security` (`action.c` `builtin_security_sandboxType`). AVM2:
`avm2_globals.c` `security_get_sandbox_type` looks at the caller's ABC, and `avm2_display.c` records movies loaded over http.
The AVM1 row runs only 3 ticks and its second load starts in `onLoadInit` on the last one, so
`actionDrainPendingLoadInitsFinal` delivers loads started by an `onLoadInit` at the end of the run. That part answers the test
harness's tick budget, not a Flash rule.

**3. Levels.** `_levelN.swapDepths(d)` moves the level to `_level(d + 16384)`. `levelByNumber` / `levelSwapDepth` / `levelRemove` replace direct
indexing of `g_levels`, so lookup by name, `_target` and unload follow the new number.

**4. Transform.** (a) Multipliers wrap to 16 bits (`ctFixed16`). The brief's "do not clamp to -128" is right; the `-128` in the test is
gnash's own expectation, not Flash's. (b) `_xscale`, `_yscale` and `_rotation` are cached on first read or write, and
`transform.matrix =` does not refresh them (`mcReadScaleRotation`, new trailing `MovieClip` fields `sr_*`).

**5. Four gnash rows.**
- `BitmapData-v8`: not an edge-pixel problem. `draw(mc, matrix)` applies the matrix to the source but **not to its `setMask` mask**.
- `LoadBitmapTest`: a JPEG gives `transparent == false`. The recompiler emits `defineBitmapNoAlpha(id)` for DefineBits and DefineBitsJPEG2. A
  `loadBitmap` call with a movie clip as `this`, or none, returns undefined.
- `masks_test`: 14 checks were wrong, not 16. A mask is hit once it has a button handler. When two clips mask each other, only the newer
  `setMask` counts (`htMaskSuperseded`, `htSkippedAsMask`). **One part is fitted, not explained:** a clip placed by the timeline stays unhittable
  after its relation is superseded, and one made by script does not.
- `DrawingApiTest`: see 7.

**6. The FP32 capture `avm1_misc`** is now a fixture and all 19 lines match. An undefined or disposed map copies the source and
returns 0. A displaced sample truncates (AVM1 only; `DM_SAMPLE_ROUND` leaves AVM2 as it was). ColorMatrix on a transparent
pixel adds the green offset into red modulo 256, the rule w1-lowq-pixels already found for AVM2. The straight colour is
truncated to a byte before the matrix.

**7. `avm1_hittest_hairline`.** Its golden is the FP32 capture (its README line says so). One rule fixes both this row and `DrawingApiTest` line 261:
Flash hits a stroke as if it lay **half a stage pixel right and down** of its centreline (`htStrokePointLocal`), with the tie rule the fills already
use. It fits all 26 hairline checks and gnash's 1.8 px stroke. Both captures are at stage scale 1.

## Checks

All on one box, against clean `dcdf7534`. Sweeps use `-O0`; the headline rows ran at default `-O2` in graphics.

| Check | Rows | Result |
|---|---|---|
| Headline rows, graphics `-O2` | 12 | 12 pass |
| Headline rows, no-graphics | 12 | 12 pass |
| Recompiler output, old against new, every SWF in avm1, from_gnash, regression, visual, from_shumway and the small suites (not two whose file names hold spaces) | 2,540 | 2,522 identical; 16 gain only the `defineBitmapNoAlpha` line; 2 differ, the two jump rows |
| Sweep, graphics: every row that uses hitTest, setMask, drag, loading, `applyFilter` or BitmapData, plus 56 AVM2 loader and filter rows | 300 | 282 pass; the other 18 give the same status and diff as the baseline |
| Sweep, no-graphics: transform, colour, scale and size rows | 100 | 95 pass; `avm1_hittest_hairline` was not fixed yet and passes now; the other 4 match the baseline |
| Regression suite, the `avm1_*` / `mixed_*` rows not in the sweeps above, no-graphics | 176 | 176 pass |
| Render canary, 208 standing rows + 8 more AVM1 image rows | 216 tests, 284 images | 283 identical by md5, 1 moved; no status change |
| Merged with `5e78b6b3` (lazy accessors): headline rows, graphics | 12 | 12 pass |
| Merged: hit-test and loading rows plus the native-residue fixtures, no-graphics | 171 | 164 pass; the other 7 have the status they had before the merge |
| AVM2 regression rows on loading, child movies and filters, no-graphics | 16 | 16 pass |

**The one moved image** is `avm1/bitmapdata_applyfilter_colormatrix`, by 1 level. It moved **onto** the golden: every pixel was 1 off
in red and blue (tolerance 1) and is now exact. That independently confirms the byte truncation in item 6. Expect it in a CI render diff.

**Not run:** the gnash rows outside these sweeps (their generated C is unchanged, but the runtime is not), the other AVM2 regression rows, and
the wasm build (no new source file). The 100-row sweep ran before the item 5 to 7 edits. After the graphics sweep and canary, one guard in
`bitmapDataLoadBitmap` was tightened (the static call is accepted first); the no-graphics headline and regression runs and the three
`loadBitmap` rows used that final code, and so did the merged runs. The canary was not repeated after the merge.

## Refuted or corrected

- Item 5's "edge pixels of `draw()`" is the untransformed mask.
- `masks_test`: "16 lines" is 14.
- `SWFRecompDocs/upstream-comparison/2026-11-hittest-shapeflag.md` §8 lists the stroke model as open and says a probe comes first. The two existing goldens were enough.

## Left for the coordinator

- `NO_GO_REGISTER.md` line 42 and `PROJECT_STATE.md` line 81 still list `sandbox_type_remote` as open. Not edited here.
- `2026-11-hittest-shapeflag.md` §8, "Left open: strokes": closed at stage scale 1 once this lands.
- Nothing in the task list is unfinished.

## New unclaimed leads

1. **AVM2 `BitmapData.draw(source, matrix)` with a masked source** may also leave the mask untransformed. `avm2_bitmap.c`, w2-avm2-display's file.
2. **AVM2 displacement sampling** probably truncates as AVM1 does. One capture settles it, then drop `DM_SAMPLE_ROUND`.
3. **Static shapes and the hit test:** whether a DefineShape line style has the same half-pixel offset.
4. Jumps out of function bodies, clip actions and init actions are still unhandled (no test has one).

## LOCAL ORACLE REQUESTS

None is needed to land this. In order of value:
1. AVM1, two loaded levels where one `swapDepths` onto the other. What we do is a guess.
2. AVM1 `loadBitmap` of a DefineBitsLossless (no alpha) image: `transparent`? We keep `true`.
3. AVM2 `draw(maskedSprite, new Matrix(1,0,0,1,5,5))` and an AVM2 copy of the `map ok` line, for leads 1 and 2.
4. `hitTest` on strokes 1, 2, 3 and 10 px wide, in a window at scale 2, for the half-pixel rule.
