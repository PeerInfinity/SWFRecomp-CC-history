# w1-avm2-ops: cheaper AVM2 operators and coercions

**Status: final.** The whole gate ran with no status, trace or picture change.

## Verdicts

| Item | Verdict | Instructions per loop iteration, clean master → patch (net of the empty loop) |
|---|---|---|
| `add`, Number + int | **GO** | 175 → 44 (int + Number 173 → 43) |
| `add`, int + int (still the first arm) | **GO** | 63 → 43 |
| `coerce` to a user class | **GO** | exact 152 → 32; 1 to 4 levels down 159–175 → 32–33 |
| Write to a typed slot (`set_*`) | **GO**, found on the way | 297–327 → 101–105 |
| Number → int / uint wrap (`urshift`, `bitand`, ...) | **GO**, found on the way | `avm2_coerce_to_u32` 239 → 41 per call |
| Fuse a comparison with the branch after it | **Already on master** | 32–49 → 32–46; nothing left to build |

- **No behaviour change found.** No difference over 753 row runs (table under "Gate"); an edge movie of 25,944 lines is identical to clean master.
- **Whole programs gain less than the micro loops:** −5.8 % instructions over 32 looping `avm2` rows, of which the best is
  −29 % and most are within 1 %. The Seedling frame itself was not timed: the SWF is not in the repo.
- **Cost: compile time.** The wasm code is smaller on four of the five rows measured, but clang does up to 12 % more work for
  it ("Size and compile time" below). Weigh this before landing: the in-browser compiler pays it.
- **One loop gets slower:** String + int on untyped locals, 705 → 727 (+3 %).
- **Not built here:** any Emscripten link. No browser or real-GPU timing exists for this patch.
- **Grade with `categories=full`** (recompiler emission and AVM2 runtime both change). No row should move.

## New files

No new source file and no new fixture. All new files are in `SWFRecompDocs/plans/session33-fanout-reports/`:

- `w1-avm2-ops-report.md`, `w1-avm2-ops.patch`
- `w1-avm2-ops-bench/`: `make_micro.py` (micro movie), `make_edges.py` (edge movie), `cgbuild.py` and `measure.py`
  (instructions per iteration), `profile_rows.py` and `loop_rows.txt` (the 32-row profile), `sizes.py` (code size),
  `gate.py` and `gate_diff.py` (row gate with an md5 of each trace and picture), `avm2_ops_edges.ours.txt.gz`
  (our own edge-movie trace; **not** a Flash recording)

## What changed

1. **Value constructors** (`avm2_integer`, `avm2_number`, ...) are `static inline` in `avm2_value.h`. They were the most
   called helpers in the profile (`avm2_integer` alone 6.5 M calls).
2. **`add`**: the recompiler emits `avm2_op_add_fast`: int + int first (overflow goes to Number), then any other pair
   of numbers, then the old `avm2_op_add`. If an operand is known to be a String, the old call is emitted directly.
   `add_i`, `subtract_i`, `increment_i` and `decrement_i` get the same treatment.
3. **`coerce`**: each ABC file has a table with one entry per multiname (24 bytes each): the kind of type it names, the
   class, and the last class that passed. The emitted code tests the last class that passed; a miss walks the
   superclasses and records the class. A null, an int to a Number type and a `void` return are settled from the table too.
   Everything else takes the old rule, which also raises #1034.
4. **Function entry** (`avm2_setup_locals`) does not leave and re-enter the call frame when the argument already has the
   declared type.
5. **Slot writes** (`avm2_op_setproperty_static_ic`): the cache hit writes the slot without the large stack frame of the
   general path.
6. **Number → int32 / uint32**: values below 9.2e18 in size use a 64-bit cast in place of `fmod`. `modulo` has an arm
   for two non-negative ints.

Under `-DAVM2_HOTLOOP_PROF` the inline `add` and `coerce` arms are off, so its counters still count every operator.

## Micro loops

callgrind, native gcc `-O1` for the generated C (the `ABC_OPT` of the browser builds) and `-O2` for the runtime, 2,000
iterations per loop, same box. "Net" subtracts the empty loop of the same build.

| Loop | clean master | patch |
|---|---|---|
| empty loop (not net) | 69 | 59 |
| int + int / with overflow to Number | 63 / 64 | 43 / 46 |
| Number + int / int + Number / Number + Number | 175 / 173 / 61 | 44 / 43 / 43 |
| Number + int into a Number local / int + int into an int local | 211 / 83 | 51 / 54 |
| String + int | 705 | **727** |
| `coerce`: exact class | 152 | 32 |
| `coerce`: subclass 1 / 2 / 3 / 4 levels down | 159 / 165 / 170 / 175 | 32 / 33 / 33 / 33 |
| `coerce`: null | 119 | 68 |
| `coerce`: two classes in turn (two coercions) | 325 | 207 |
| `iflt` / `ifge` / `lessthan`+`iftrue` / `equals`+`iftrue`, ints | 38 / 47 / 38 / 49 | 38 / 44 / 38 / 46 |
| the same, Numbers | 32 / 41 / 32 / 43 | 32 / 38 / 32 / 40 |
| the same, Number and int | 35 / 44 / 35 / 46 | 35 / 41 / 35 / 43 |
| read a Number / int slot | 32 / 31 | 32 / 31 |
| write a Number / int / object slot | 320 / 297 / 327 | 101 / 102 / 105 |
| read, add, write | 535 | 188 |
| mixed int operators / mixed Number operators | 243 / 252 | 146 / 79 |

A wrong class raises #1034 in both; the micro movie's trace is identical in both.

**What to expect in Seedling (arithmetic, not a measurement).** Its notes count 19.97 M `add` in the frame, 99.9 % of
them Number + int, and 11.93 M `coerce Entity` at depth 1 with the classes in runs. At 131 and 127 instructions saved
each, that is about 2.6 G and 1.5 G fewer instructions in the frame. The second assumes that nearly all coercions hit.

## 32 looping `avm2` rows

Total 11,213,542,231 → 10,564,366,174 instructions (−5.8 %); traces equal on all 32. Rows that moved by more than 1 %:

| Row | clean master | patch | change |
|---|---|---|---|
| `bitmapdata_copypixels_blend` | 1,924,391,442 | 1,366,803,463 | −29.0 % |
| `bitmapdata_pixeldissolve_image` | 65,684,257 | 57,536,453 | −12.4 % |
| `bitmapdata_copypixels_alpha_combine` | 456,513,739 | 419,736,087 | −8.1 % |
| `cryptscore` | 59,300,788 | 56,243,177 | −5.2 % |
| `pixelbender_ordered_dither` | 206,809,185 | 197,331,950 | −4.6 % |
| `bitmapdata_copypixels_blend_over` | 663,286,859 | 642,623,448 | −3.1 % |
| `stage3d_texture_bytearray` | 347,246,545 | 339,725,159 | −2.2 % |

Five `stage3d` rows go up by 0.1–0.2 %. The growth is in `context3d_draw_triangles` (runtime, 1,672 M → 1,676 M), which
the patch does not edit; the likely cause is that gcc now inlines the value constructors into it.

### The ten helpers that generated code calls most

| Helper | calls | own instructions per call, master → patch | Would a cheap inline arm halve it? |
|---|---|---|---|
| `avm2_integer` | 6,466,375 | inlined by this patch | done |
| `avm2_op_callproperty_ic` | 2,796,822 | about 96, plus the callee's entry | no; the cost is the call itself |
| `avm2_number` | 2,271,849 | inlined by this patch | done |
| `avm2_object_value` | 1,808,700 | inlined by this patch | done |
| `avm2_op_add` | 1,800,225 | 20,750 calls left | done |
| `avm2_debug_line` | 1,689,775 | 21 | yes, but only movies with debug info pay it |
| `avm2_op_getglobalscope` | 1,181,061 | 8 | yes in principle; small in total |
| `avm2_op_getslot` | 1,117,683 | 15 | tried and dropped: see below |
| `avm2_op_pushscope` | 1,104,196 | 20 | tried and dropped: see below |
| `avm2_setup_locals` | 1,102,449 | 216 → 176 | no, but it is the largest cost left per call |

Inline arms for `pushscope` and `getslot` added about 1.3 % of wasm for little gain, so they are not in the patch.

## Size and compile time

`sizes.py`: generated C, native object text (gcc `-O1`) and wasm function code (clang `--target=wasm32 -O1`, compiled but
not linked), bytes.

| Row | C | native text | wasm code |
|---|---|---|---|
| `agal_compiler` | 451,686 → 451,867 | 199,837 → 208,950 | 312,136 → 285,561 (−8.5 %) |
| `bitmapdata_copychannel` | 107,084 → 107,109 | 59,583 → 58,351 | 73,851 → 66,727 (−9.6 %) |
| `error_geterrormessage` | 27,711 → 27,711 | 13,619 → 13,287 | 18,904 → 17,527 (−7.3 %) |
| `stage3d_raytrace` | 3,166,518 → 3,168,333 | 1,377,404 → 1,425,070 | 1,960,273 → 1,875,001 (−4.3 %) |
| `away3d_advanced_shallow_water_demo` | 10,502,850 → 10,509,565 | 3,920,234 → 4,174,118 | 6,616,813 → 6,630,101 (+0.2 %) |

**Compile time.** Work done by clang for the wasm object, in its own instructions (callgrind on `clang -cc1`, one run each; it
does not depend on how busy the box is):

| Row | clean master | patch | change |
|---|---|---|---|
| `bitmapdata_copychannel` | 2.71 G | 2.66 G | −2.1 % |
| `agal_compiler` | 16.10 G | 17.32 G | +7.6 % |
| `stage3d_raytrace` | 76.93 G | 85.98 G | +11.8 % |

`away3d_advanced_shallow_water_demo` was only timed: 36–54 s on clean master, 45–62 s with the patch, always slower with the
patch (+15 to +25 %). Seconds on this box vary by up to 40 % between equal runs, so they do not say which arm costs most.

## Semantics

- **Edge movie** (`make_edges.py`): 32 × 32 values under 20 binary operators, the 32 values under 12 unary ones, and the 32
  values coerced to 11 declared types by operator, slot and parameter. The values include NaN, −0, both infinities, the
  ends of int and uint, ±2^28 and their neighbours, null, a null String, a `Date` (so `Date + int` is a string), and two
  objects whose `valueOf` traces when it runs. It raises #1034 for wrong classes and #1009 for a slot read and write
  through null. 25,944 lines, identical on clean master and on the patch.
- **Self-checks:** with `-DAVM2_ARITH_VERIFY -DAVM2_COERCE_VERIFY -DAVM2_IC_SLOT_VERIFY -DAVM2_CLASS_MEMO_VERIFY` the fast
  paths those flags cover are compared with the old rules, and the program aborts on a difference. No abort and the same
  trace on the edge movie; no abort on 84 corpus rows.
- **Atoms at the 2^28 limit:** `avm2_sort_int_atoms` and `avm2_sort_int_atoms_32bit` are in the gate below. The patch does
  not change which kind of value an operator returns.

## Gate

Clean master and patch on the same box, `--recompile`, with the md5 of the raw trace and of each picture compared.

| Rows | Mode | Pictures | Pass / fail, clean master and patch alike | Different |
|---|---|---|---|---|
| `from_avmplus`: the 140 named by the brief and 150 others | no-graphics | – | 289 / 1 | 0 |
| `avm2`: 100 | no-graphics | – | 99 / 1 | 0 |
| `avm2`: 34 of those | graphics | 7 | 34 / 0 | 0 |
| `from_avmplus`: 20 of those | graphics | – | 20 / 0 | 0 |
| `regression`: the 135 AVM2 rows | no-graphics | – | 135 / 0 | 0 |
| `regression`: the same 135 | graphics | 54 | 135 / 0 | 0 |
| Render canary: its 39 `avm2` rows | graphics | 39 | 39 / 0 | 0 |

- The two failing rows (`from_avmplus/ecma3/Statements/eforin_001` and `avm2/audio_computespectrum`) fail on clean master with the same output.
- The canary's other rows (AVM1 and other suites) were not run: the patch touches only AVM2 code.
- **Base of the comparison:** `2ebe3ad2`. The patch is cut from the merge with master at `7dddf4c9`. Since `2ebe3ad2` master
  changed nothing under `SWFRecomp/`, and in the AVM2 runtime only the text of #1009 and #1010 (`avm2_error.c`).
- **Run again on the merged tree:** the micro movie (same trace and instruction counts as above), the edge movie (same trace as
  clean master at `7dddf4c9`), and 10 regression rows in graphics mode, all passing. Those include both `avm2_sort_int_atoms*`
  rows and the two AVM2 fixtures that master had gained. The full gate, the self-check runs and the 32-row profile were
  not repeated after the merge.

## Expected-flip ledger

- **Trace axis:** none.
- **Pixel axis:** none.

Any flip in CI is a fault of this patch.

## Not finished, and how to finish it

1. **Browser build.** There is no Emscripten here. The generated C and the five changed runtime files compile for wasm32 with clang
   but were never linked or run. The coordinator should build one demo with `SWFRecomp/scripts/build_wasm_avm2.sh` and run it.
2. **Seedling's level load.** Time the frame before and after on a real GPU; that decides whether the two levers paid off.
3. **In-browser compile time.** Time one large movie in the browser recompiler. If it is too slow, emitting the plain
   `avm2_op_add` is the first arm to give up; the runtime's own Number + int arm stays.

`PROJECT_STATE.md` §4 track 6 should then drop "counted but not built". Its line on compare→branch fusion is about
contributing it to Ruffle, not about work left here.

## New unclaimed leads

- `avm2_op_setslot` (84 instructions per call, 355,392 calls) finds its slot with a linear scan (`find_slot_entry`).
- `avm2_setup_locals` and `avm2_callstack_push` are the largest cost left per function call.
- `istype` and `astype` could use the coercion table.
- The null case of `coerce` (68) still leaves the emitted code.

## LOCAL ORACLE REQUESTS

- `FLASH:` the movie written by `w1-avm2-ops-bench/make_edges.py`, trace, 1 frame. Compare with
  `avm2_ops_edges.ours.txt.gz`. A difference is an old fault, since clean master prints the same. With Flash's trace the
  movie can become a `regression/` fixture; none was added because our own output is not an oracle.
