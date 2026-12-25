# w2-avm2-rules: small AVM2 rules against new Flash captures

**New files in the patch** (all under `ruffle-tests/tests/swfs/regression/`; the patch is `--binary`, so it holds the SWFs):
- `_lib/abcasm.py`: a small ABC assembler, used by the generators below and by the oracle builder
- `avm2_concat_identity/`, `avm2_typed_nulls/`, `avm2_blend_alpha/`, `avm2_sort_int_atoms/`, `avm2_weak_dictionary_keys/`: `create_test_swf.py`, `test.swf`, `test.toml`, `output.txt` each
- `avm2_sort_int_atoms_32bit/`, `avm2_autosize_center_tie/`: `test.swf`, `test.toml`, `output.txt` each

**New files outside the patch** (under `SWFRecompDocs/plans/session32-fanout-reports/`): this report, `w2-avm2-rules.patch`, `w2-avm2-rules-oracles/build_oracles.py`.

**Outside the patch, take from the branch:** `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at EOF), `ruffle-tests/policy/ACCEPTED_DIFFS.md`
(one entry and one table row), `ruffle-tests/tests/swfs/regression/README.md` (6 rows, one sentence), `ruffle-tests/tests/swfs/avm2/ignored_tests.txt` (one entry).

Grade with **`categories=full`** (recompiler emission and AVM2 runtime). No no-graphics-only code is touched. No image baseline run is needed.
Upstream Ruffle: 8ac301c9348f11229d988b301eec4727d758e2fe. No `flash_fixes` candidates.

## Verdicts

| Item | Verdict | Corpus trace | What the capture says |
|---|---|---|---|
| 1. `ConcatIdentity` | **GO** | 0 | 11 of 11 lines now match (7 before) |
| 2. `TypedNulls` | **GO** | 0 | 38 of 38 lines (26 before) |
| 2. `BlendAlpha` | **GO** | 0 | 1,100 of 1,100 pixels; a line is one mode and one destination alpha, 79 of 110 lines were wrong |
| 3. `WeakKeys` | **GO**, with a limit | 0 | 120 of 120 lines (0 before). Ours still drops plain keys later than Flash |
| 4. centred `autoSize` | **confirmed, no code change** | 0 | half up; half to even is refuted |
| 5. `AtomSort` | **GO** | 0 | 2^28 holds on Windows; **2^53 is refuted**: the 64-bit limit is 2^31 |
| 6. `simplebutton_childevents_script_order` | **NO-GO** | 0 | the brief's premise is wrong, and so is the hash-table idea on this evidence |
| 7. `displayobjectcontainer_stopallmovieclips_nonconstructed` | **NO-GO by design** | 0 | the golden is Flash's output up to its own crash |
| 8. `Timer` stack frames | **request written, nothing changed** | 0 | |

No corpus row changes status. The gain is that rules which were guesses are now measured, plus 7 new fixtures.

## Before and after

Graphics mode at -O2, `--recompile`, same box. Before = clean `b85d1220`; after = this branch with that master merged in. The *before* leg was also run on `f774a516`, where the work started, and the *after* leg on `cb009077`, the master the patch is made against: the same results each time. The fixtures were copied into the *before* tree.

| Test | Before | After |
|---|---|---|
| `avm2/dictionary_weak_keys` | pass | pass |
| `avm2/blend_transform` | pass, picture 0 wrong channels | the same |
| `avm2/array_sort_swf10_64bit`, `avm2/array_sort_swf10_32bit` | pass | pass |
| `avm2/primitive_bound_methods` | pass | pass |
| `avm2/coerce_to_primitive_side_effects_with_nulls` | pass | pass |
| `from_shumway/acid/acid-text-x` | trace pass, picture FAIL 594 | the same |
| `avm2/simplebutton_childevents_script_order` | `ruffle_matched` | the same |
| `avm2/displayobjectcontainer_stopallmovieclips_nonconstructed` | `ruffle_matched` | the same |
| `regression/avm2_concat_identity` | mismatch, 4 lines wrong | **pass** |
| `regression/avm2_typed_nulls` | mismatch, 12 | **pass** |
| `regression/avm2_blend_alpha` | mismatch, 79 | **pass** |
| `regression/avm2_sort_int_atoms` | mismatch, 14 | **pass** |
| `regression/avm2_weak_dictionary_keys` | mismatch, 120 | **pass** |
| `regression/avm2_sort_int_atoms_32bit` | pass | pass |
| `regression/avm2_autosize_center_tie` | pass | pass |

The fixtures were also run without `--mode=graphics`: the same results on both trees, except that `avm2_autosize_center_tie` was run in graphics mode only.

## Wider checks

Graphics mode, on `f774a516` plus this patch. To save time these runs were built at -O0; the table above is -O2, like CI. Master then moved to `b85d1220`; its only AVM2 changes are a Date rule and
one size helper. After that merge I ran 69 rows again at -O2 (the headline rows, all non-Stage3D dictionary rows under GC stress, `avm2_date_clock_changes`, a sample of the rest): same results. `cb009077` (gradients) then got the headline rows only. The canary was not repeated on either.

- **Dictionary rows under GC stress** (`AVM2_GC_STRESS=1`): 61 rows. That is every row of avm2, from_avmplus, from_shumway and regression whose SWF names `Dictionary` (55), the other new fixtures and two GC rows.
  All 61 traces pass. Five Stage3D pictures fail with exactly the baseline's channel counts: `away3d_advanced_shallow_water_demo` 1,064,190, `stage3d_bitmap` 177, `stage3d_fractal` 1,104,160, `stage3d_raytrace` 660,000, `stage3d_texture` 4,042.
- **Rows near the change** (sorting, `BitmapData`, coercion, text, null, XML, loaders): 167 more. All as in the baseline: `coerce_property` and `simplebutton_childevents_script_order` are `ruffle_matched`; the pictures of `blend_scroll` (391) and `acid-text-x` (594) fail as before.
- **Regression suite:** the 64 remaining `avm2_*` rows pass, except the pictures of `avm2_layer_group_alpha` (2,320) and `avm2_layer_group_erase` (117), which fail the same on clean master. With the canary and the
  rows above, every `regression/avm2_*` row has been run.
- **Render canary**, all 251 members, before against after: **314 of 314 pictures identical**, no trace or image status change. No member was added: the blend arithmetic is graded pixel by pixel in the trace of `avm2_blend_alpha`.

- **Generated code:** old and new recompiler on 3,775 SWFs (avm2, from_shumway, from_avmplus, regression). Apart from the renamed null helper only
  `regression/avm2_concat_identity` differs. No corpus SWF has a string sum that the new rule treats differently. avm1, from_gnash and the small suites were not compared.

## EXPECTED-FLIP LEDGER

- **Trace axis:** no corpus row changes. Seven new rows, all `pass`: `regression/avm2_concat_identity`, `avm2_typed_nulls`, `avm2_blend_alpha`,
  `avm2_sort_int_atoms`, `avm2_sort_int_atoms_32bit`, `avm2_weak_dictionary_keys`, `avm2_autosize_center_tie`.
- **Pixel axis:** nothing.
- `displayobjectcontainer_stopallmovieclips_nonconstructed` leaves the *filtered* report (new ignore entry). Its status stays `ruffle_matched`.
- Any other flip is not mine or is a bug of mine.

## Mechanisms and evidence

**1. String sums** (`SWFRecomp/src/abc/abc_emit.cpp`, `concat_slot`). Equal trees of `+` over string literals share one object until the next label. Exception handlers are
labels like any other, so methods with handlers are no longer excluded. Nested sums are matched as trees. Class and script initialisers stay excluded: Flash prints
`static init false`, which fits an interpreted method (our reading; the capture shows only the result).

**2a. Nulls** (`avm2_value.h:89` `null_is_string`). A null coerced to String is a *String null* and counts as a primitive when `toString` or `valueOf` returns it. Every other null
does not. We had it the other way round: only the literal was marked. String-typed native getters return the String null; that part follows from their declared type and is not captured
one by one. `Namespace`/`QName.uri` is untyped and was left alone.

**2b. Blend modes** (`avm2_bitmap.c:212` `blend_complex_channel`). On premultiplied bytes, `(s (255 - da) + d (255 - sa) + T) / 255`, truncated once at the end:

| Mode | T |
|---|---|
| multiply | `s d` |
| lighten / darken | max / min of `s da` and `d sa` |
| difference | the distance of the two |
| invert | `(da - d) sa`, with s = sa |
| overlay (test `2d <= da`), hardlight (test `2s <= sa`) | `2 s d`, else `sa da - 2 (da - d)(sa - s) - 1` |

Result alpha is `sa + da (255 - sa) / 255` truncated; subtract is `min(sa + da, 255)`. Normal, screen and add were already exact.
*Held out:* the form was fitted on multiply, lighten, darken and difference (1,200 of 1,200 channels; the next best rounding gives 914). Overlay and hardlight were then predicted and
**missed** 17 and 21 of 300 channels. All misses were in the upper branch on exact multiples of 255, and the `- 1` fixes both modes. So the shared form is confirmed out of sample, but
the `- 1` was found *on* the held-out modes and has no independent test.
Pixels right before, of 100: multiply 19, lighten 25, darken 20, difference 21, subtract 19, invert 6, overlay 14, hardlight 10 (from a model of the old code in Python).
*Extrapolated:* the old shortcut "destination alpha 0 gives the source" is gone, because the formula gives that for every mode but INVERT, which now gives white times the source alpha. Request 3.

**3. Weak keys** (`avm2_gc.c` `trace_object`, `gc_collect`). Each capture line reads `0,1,1,1`: the `Object` key is gone by the first `enterFrame` with nothing allocated, the unreachable `Sprite`
key stays through 120 frames and 192,000 allocations, the reachable key and the strong dictionary keep theirs. Three runs are identical. That fits reference counting plus a rare full collection;
this is our reading, not a measurement. Ours keeps display object keys while the heap is below 8 MB. Plain keys still go at the next collection, every 512 KB, so **later than Flash**. The
cadence is bounded above by `avm2/dictionary_weak_keys` (6,020 objects) and is otherwise still a choice. Above 8 MB, for other key kinds, and for keys in reference cycles, nothing is measured. Request 2.

*Cost* of the cadence in a movie with a weak dictionary (native, one run each):

| Movie | Collections | GC time | User time | with a 4 MB watermark |
|---|---|---|---|---|
| 3,000 allocations per frame, 120 frames | 65 | 34 ms (median 0.5, max 0.86 ms) | 0.064 s | 0.032 s |
| 30,000 allocations per frame | 14 | 16 ms | 0.276 s | 0.251 s |
| 15,000 live objects, about 19 MB, so the normal cadence | 3 | 2.8 ms median | no measurable difference | |

About 0.3 ms per frame at worst here. I kept 512 KB.

**4. Centred field** (`avm2_text.c` `et_relayout`, comment only). All seven widths match ours: 168, 168, 168.05, 168.05, 168, 168.05, 167.95. `l+0_r+2` separates the two roundings.

**5. Integer atoms** (`avm2_array.c:862`). In the 64-bit player 2^31 - 1 is an integer atom and 2^31 is a double. The 32-bit player's limit of 2^28 is confirmed by the Windows
capture, which we already matched. -2^31 itself is not in the capture. Request 4.

**6. Button** (no change). *Refuted:* "exchanging the characters matters". By **role** (up, over, down) all four captures give one order: Down, Over, main timeline, Up. In `d` only the class names
move, because the characters did. So nothing here depends on characters, and a hash of characters or addresses is not supported.
*Also refuted:* `a` is not a control. The corpus button's up state has **two** records (characters 8 and 7) and wave 1's builder kept one, so the up state was built differently.
The captures were also pinned runs, and s28 found that a pinned run reorders this very test while `--no-pin` equals the golden (`trace-provenance.md:149`). The captures therefore cannot be compared with the golden.
The open question is the order among three roots (main timeline, Down, Over) and why it changes between frames 1 and 2. **Completion:** request 5.
Proposed text for `NO_GO_REGISTER.md:60`, last column: "FP32 `--no-pin` traces of `w2-avm2-rules-oracles` `script_order_*`, three runs each. The s32 wave 1 captures were pinned and dropped an up record".

**7. Stop all clips** (no change). `test.toml` says the SWF crashes Flash Player, and the golden (provenance: Flash) stops there. Our 15 extra lines equal Ruffle's. Register line 53 already ruled this; the
missing `ACCEPTED_DIFFS.md` entry is now written.

**8. Timer** (no change). `avm2_display.c` `timer_fire_entry` adds frames for `setTimeout` / `setInterval` only. A `Timer` listener prints just `at Test/onTimer()`, while a script's own `dispatchEvent` already shows
`dispatchEventFunction` and `dispatchEvent`. Request 1.

## Notes for landing

- The patch is against `cb009077`. `RUFFLE_VS_FLASH_DIFFERENCES.md` conflicts whenever another worker appends to it: keep both entries.
- `avm2_null_object()` is gone; use `avm2_null()` (object) or `avm2_null_string()`. A sibling patch that calls the old name will not compile.
- `avm2_{display,text}.c`: one-line edits only (String null getters, one comment).

## New unclaimed leads

- Flash's immediate loss of a plain weak key could be had with a reference count on dictionary keys only. No row needs it.

## LOCAL ORACLE REQUESTS

SWFs: `python3 SWFRecompDocs/plans/session32-fanout-reports/w2-avm2-rules-oracles/build_oracles.py ruffle-tests/tests/swfs <out>`. They are hand-assembled; ours runs all of them, Flash has not seen them. The seven
fixtures' own SWFs are hand-assembled copies of the captured `.as` files as well: running them once in Flash would close that gap.

1. FLASH: `timer_stack` (SWF 18), trace, 30 frames, direct. Which frames follow `Test/onTimer()`, `onComplete`, `onTimeout` and `onFrame`, and the uncaught error of `onThrow`. A debug player prints the most.
2. FLASH: `weak_unread`, trace, 110 frames, and `weak_kinds`, trace, 60 frames, direct, two runs each. `weak_unread` reads each dictionary once, so it shows whether our captures were affected by the reading. `weak_kinds` has 15 kinds of key, one in a cycle.
3. FLASH: `blend_zero`, trace, 1 frame, direct. 11 modes onto alpha 0 and from alpha 0. INVERT is the one in doubt.
4. FLASH: `atom_min` (**SWF 10**), trace, 1 frame, direct, Linux **and** Windows. The limits at -2^31 and -2^28.
5. FLASH: `script_order_corpus`, `script_order_reversed`, `script_order_one_up`, `script_order_swapped`, trace, 3 frames, **`--no-pin`**, three runs each. `corpus` rebuilds the test's own button and must equal the golden.
