# w1-avm2-small: small AVM2 rows and two shape images

**New files** (on the branch, outside the patch; all under `SWFRecompDocs/plans/session32-fanout-reports/`):
- `w1-avm2-small-report.md`, `w1-avm2-small.patch`
- `w1-avm2-small-oracles/build_oracles.py` (builds 11 oracle SWFs from two corpus tests)
- `w1-avm2-small-oracles/{AtomSort,BlendAlpha,ConcatIdentity,TypedNulls,WeakKeys}.as` (oracle sources, never compiled)

**In the patch:** `SWFRecomp/src/swf.cpp`, `src/abc/abc_emit.cpp`, `include/abc/abc_typemodel.hpp`; `SWFModernRuntime/`
`avm2_{array,bitmap,class,dictionary,gc,text,value}.c`, `avm2_{gc,object,value}.h`; `ruffle-tests/verify_output.py`;
`ruffle-tests/render_canary_tests.txt` (2 members at EOF).
**Outside the patch, take from the branch:** `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at EOF),
`ruffle-tests/policy/RUFFLE_COMPAT_TWEAKS.md` (one note), `ruffle-tests/tests/swfs/avm2/ignored_tests.txt` (four entries removed).

Grade with **`categories=full`** and images (recompiler emission and AVM2 runtime). No no-graphics-only code is touched.
Upstream Ruffle: 8ac301c9348f11229d988b301eec4727d758e2fe.

**Two flash_fixes entries must land with the patch**, or one trace row and one image row fail: see "flash_fixes candidates".

## Verdicts

| Item | Verdict | Trace | Pixel |
|---|---|---|---|
| 1. `define_shape_style_count/swf1`, `swf2` | GO; the brief's cause was wrong | 0 | **+2** |
| 2. `avm2/blend_transform` | GO; no colour transform is involved | **+1** | **-1** until the FP32 picture replaces Ruffle's |
| 3. `acid/acid-text-x` | GO on one sample | **+1** | still fails, 591 to 594 |
| 4. `avm2/dictionary_weak_keys` | GO | **+1** | |
| 5. `avm2/primitive_bound_methods` | GO; small, not L | **+1** | |
| 5. `avm2/coerce_to_primitive_side_effects_with_nulls` | GO; small, not L | **+1** | |
| 6. `avm2/array_sort_swf10_64bit` | GO, with a toml key on the `_32bit` row instead of a golden swap | **+1** | |
| 7. `avm2/simplebutton_childevents_script_order` | HOLD: four SWFs ready to capture | 0 | |

Six `ruffle_matched` traces become `pass`.

## Before and after

Graphics mode, same box. Before = clean master `da00181c6`, after = this patch on it. `rm` = `ruffle_matched`; the number is wrong channels.

| Test | Trace before | Trace after | Picture before | Picture after |
|---|---|---|---|---|
| `swf/define_shape_style_count/swf1`, `output.fp32` | pass | pass | FAIL 2,800 | **pass 0** |
| `swf/define_shape_style_count/swf2`, `output.fp32` | pass | pass | FAIL 2,800 | **pass 0** |
| `avm2/blend_transform` | rm | **pass** | pass 0 | FAIL 7,500, max 1 (Ruffle's picture) |
| `from_shumway/acid/acid-text-x` | rm | **pass** | FAIL 591 | FAIL 594 |
| `avm2/dictionary_weak_keys` | rm | **pass** | | |
| `avm2/primitive_bound_methods` | rm | **pass** | | |
| `avm2/coerce_to_primitive_side_effects_with_nulls` | rm | **pass** | | |
| `avm2/array_sort_swf10_64bit` | rm | **pass** | | |
| `avm2/array_sort_swf10_32bit`, with the toml key | pass | pass | | |
| `avm2/simplebutton_childevents_script_order` | rm | rm | | |

The traces are the same without `--mode=graphics`, before and after.

## Mechanisms, evidence, refutations

**1. Line style index cut to 8 bits** (`SWFRecomp/src/swf.cpp`, stroke emission). *Premise refuted:* the 0xFF style count was already
read correctly for both tags. The shape's path uses line style 300, and `u8 line_style_i` made it 44, the red one. Now `u32`. The two
`fp2` images, not a target, match as well (2,800 to 0 wrong channels each).

**2. Result alpha of a blended `draw` is truncated** (`avm2_bitmap.c` `blend_complex`). *Premise refuted:* the call passes no colour
transform; it is DIFFERENCE of 0xaaeeeeee over 0xddff0000. The exact result alpha is 243.67. The trace (`6da6a6`) and Flash's stage pixel
(116, 171, 171) each need 243; rounding gives 244, then 0x6c and (115, 170, 170). SUBTRACT and SCREEN already truncated here.
The corpus picture is Ruffle's. Against the FP32 picture in the history repo our new render has no differing pixel.
Only this one alpha pair is captured (request 3).

**3. Centred `autoSize` field** (`avm2_text.c` `et_relayout`). The field is 4,281 twips wide and centred on 5,460, so its left edge is
3,319.5; Flash prints the position of 3,320, we truncated to 3,319. Now the half goes up. This needs no change of glyph advances, which agrees with the
refutation in the s31 `VERDICTS.md`. The centred fields of that s31 capture all have even widths: they agree with us before and after,
and cannot test the rule. "Half up" and "half to even" both fit the one sample (request 2 separates them).
Its picture differs in glyph edges, not in position by a twip, and is not explained here.

**4. Weak keys** (`avm2_gc.c` `weak_dict_sweep`, `avm2_dictionary.c`). *The rule the line needs:* an entry whose key nothing else reaches is
gone after about 6,000 small allocations over 20 ticks. The collector can keep it between ticks: the mark skips the keys of weak dictionaries,
and once it is complete the entries with unmarked keys are deleted, before the sweep frees the keys. Nothing is collected inside a method.
Our 4 MB threshold never fired in so short a movie, so while a weak dictionary is alive and the heap is below 8 MB, a collection runs every 512 KB.
Larger heaps keep their cadence. **512 KB is chosen, not measured from Flash**; the row also passes at 300 KB to 1 MB. Request 5 asks for the real timing.
Movies with a weak dictionary and a small heap collect more often than before; I did not measure the cost.

**5a. Same concatenation, same string** (`abc_emit.cpp` `concat_slot`). Flash prints `true` for two evaluations of `"ab" + "c"` in one
expression and `false` against the literal `"abc"`. The recompiler now reuses the first result when the same two string literals are added again with no
label between, outside methods with exception handlers and outside interpreted ones. Only a bound method can show it. That Flash's JIT
does this as common-subexpression elimination is my inference, **unverified** (request 4). Over the corpus, five SWFs change:
this row and `from_avmplus` `e11_4_6`, `e11_4_7`, `ereplace_001`, `e9_3_1_1`, all still pass.

**5b. Object nulls** (`avm2_value.c` `avm2_null_object`, `is_primitive_result`). The register priced this L: a second null kind through every
coercion. It is small if only the `null` literal carries a mark: it lives in the padding word of `Avm2Value`, `kind` stays NULL,
so no compare or switch sees it, and a String coercion drops it. `toString`/`valueOf` returning a marked null is not a primitive. A null
from a native property, or an unset `Object` variable, is unmarked and keeps today's behaviour; whether Flash agrees is **unverified** (request 4).

**6. Atom width** (`avm2_array.c` `normalize_to_int_atom`). *The register's completion is refuted:* swapping the `_32bit` golden breaks
flash_fixes rules 1 and 4, because the s30 captures show that Linux FP32 prints one golden and Windows FP32 the other. Re-derived: below SWF 11 two
integer atoms compare by `(a - b) << 3` cut to 32 bits. A 32-bit player keeps integers in the atom below 2^28, a 64-bit one below 2^53. That gives
both goldens. The default is now 64-bit; `mock_avm2_atom_bits = 32` in a `test.toml` selects 32-bit, as the s30 policy entry proposed.
Integers above 2^31 are untested (request 4).

**7. Button state order.** Frame 1 runs Down, Main, Up, Over; frame 2 Main, Up, Down, Over. Only the place of Down on frame 1 is wrong in ours;
frame 2 already matches. No rule was guessed. `build_oracles.py` makes four SWFs from the test's own, each with three main frames, and removes the
`stop()` calls that would keep the states on their second frame. We ran them: ours keeps one order whatever the records and depths say.

## Checks

All on this box, two tests at a time.

- **Gate, after the patch, 255 rows:** the AVM2 dictionary, sort, blend, button, `autoSize` and null/coercion rows, and the shape, line and
  stroke rows of `swf/` and `visual/`, picked by scanning the SWFs. Every trace or picture that does not pass is in the s32 baseline lists with the same
  numbers, except the two pictures in the table above. The gate was compared with those lists, not with a second local run.
- **Generated code, old against new recompiler, 5,138 SWFs** (every suite): drawing data changes only for the two
  `define_shape_style_count` rows; five SWFs gain a shared concatenation; the rest differ only in the null literal and in coercions of it that now run.
  AVM1 output is identical.
- **Regression suite, 105 rows** (every `avm2_*`, sort and shape row): all traces pass; `avm2_layer_group_alpha` (2,320) and `avm2_layer_group_erase` (117)
  fail their pictures with the baseline's numbers.
- **Render canary, 109 AVM2 and shape members of the list, both legs, 125 pictures:** 122 identical. The three that differ are
  `define_shape_style_count/swf1` (both pictures) and `avm2/blend_transform`. The AVM1 members were not rendered: their generated code
  is identical and the runtime edits are in AVM2 files.
- **GC stress** (`AVM2_GC_STRESS=1`): 10 rows (5 dictionary, 3 `avm2_gc_*`, 2 concatenation) pass.
- **After merging master `312af8e3`** I re-ran 73 rows (all headline rows, the dictionary, sort, blend, coercion, button and autosize rows, and some of
  master's new ones): same results as before the merge. `avm2/error_1034_debug_string` is still
  `ruffle_matched` here only because I did not re-download the mirrors, so master's new flash_fixes entry for it is not applied. The full gate, the canary and the regression sweep were **not** repeated on the merged tree.
- Of `from_avmplus`, only the sort, dictionary and concatenation rows ran here; the null mark reaches every AVM2 row, so CI's `full` run is the real check.


## Expected-flip ledger

Trace, `ruffle_matched` to `pass`: `avm2/blend_transform`, `avm2/array_sort_swf10_64bit`, `avm2/dictionary_weak_keys`, `avm2/primitive_bound_methods`,
`avm2/coerce_to_primitive_side_effects_with_nulls`, `from_shumway/acid/acid-text-x`.
Trace, `pass` to fail: `avm2/array_sort_swf10_32bit`, **only if** the toml entry below is missing.
Pixel, fail to pass: `swf/define_shape_style_count/swf1` and `swf2`, comparison `output.fp32` (`output.fp2` also reaches 0).
Pixel, pass to fail: `avm2/blend_transform` (7,500 channels, max 1), **only if** the picture entry below is missing.
Pixel, still failing: `from_shumway/acid/acid-text-x`, 591 to 594.
No other row should move.

## flash_fixes candidates (for the coordinator; `fixes.json` is not edited)

1. `avm2/array_sort_swf10_32bit/test.toml`, `kind: "toml"`: upstream sha256 `a1cdd28e8b4ac0f786fc1d5f63a650d89365cedb6d5d6f7a9ed2fac66359b28f`;
   content `num_ticks = 1` and `mock_avm2_atom_bits = 32`. Evidence:
   `SWFRecomp-CC-history:SWFRecompDocs/plans/session30-fanout-reports/w1-local-oracles/w1-rm-avm2/avm2_array_sort_swf10_32bit.r1.{lnx,win}.txt`.
2. `avm2/blend_transform/output.expected.png`: upstream sha256 `7e717b5f60b0fb2f093f10da2ee8e70d61cc5cca69451a297bb39171534e1a8d`; replace with
   `SWFRecomp-CC-history:SWFRecompDocs/plans/session27-fanout-reports/golden-provenance/avm2__blend_transform__output.png` (Linux). I found no
   Windows capture, which rule 1 needs (request 3).

`NO_GO_REGISTER.md`: the rows for the array_sort split, typed nulls and `primitive_bound_methods` can be closed; the button row's reopen
condition is request 1.

## New unclaimed leads

- In the oracle SWFs our button states run no frame script on the third tick, although their two frames should loop. Request 1 shows whether Flash does.
- Unmarked nulls: if request 4 shows that a native `null` or an unset `Object` variable is an object null in Flash, mark it at its source (one line each).
- `from_shumway/acid/acid-text-x` picture: 594 channels in a LOW-quality text row, now that its position is right.

## LOCAL ORACLE REQUESTS

SWFs: `python3 SWFRecompDocs/plans/session32-fanout-reports/w1-avm2-small-oracles/build_oracles.py ruffle-tests/tests/swfs <out>`. SWFs cannot be
committed there (`.gitignore`). The `.as` files need mxmlc and have never been compiled.

1. FLASH: `button_a_control`, `button_b_records_reversed`, `button_c_depths`, `button_d_characters`, trace, 4 frames, direct. Compare the order of the
   `//... frame N` lines and of the constructor lines. `a` is the control: its first two frames must equal the test's golden. `b` tests record order,
   `c` depth, `d` character or class.
2. FLASH: `text_l+0_r+0`, `text_l+0_r+1`, `text_l+0_r+2`, `text_l+0_r+3`, `text_l+1_r+0`, `text_l+1_r+1`, `text_l-1_r+0`, trace, 1 frame, direct. Compare the
   printed position with half up, half to even and truncation. `r+2` separates the first two (3,320.5).
3. FLASH: `avm2/blend_transform` (the corpus SWF), image, 1 frame, direct, **Windows**: must equal the Linux picture for the golden swap.
   FLASH: `BlendAlpha.as` (SWF 15), trace, 1 frame, direct: result alpha and colour of 11 modes over 10 x 10 alphas.
4. FLASH: `AtomSort.as` (**SWF 10**), trace, 1 frame, direct, Linux **and** Windows: which values are integer atoms.
   FLASH: `ConcatIdentity.as` and `TypedNulls.as` (SWF 15), trace, 1 frame, direct: how far each rule reaches.
5. FLASH: `WeakKeys.as` (SWF 15), trace, 130 frames, direct, three runs: the frame at which each weak key goes, and whether it ever goes inside a method.
