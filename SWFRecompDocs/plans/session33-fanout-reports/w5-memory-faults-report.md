# w5-memory-faults: AVM1 reads outside memory, a leak and a quadratic walk

**Status: final.** Needs **both modes** (the patch touches `swf_core.c` and `tag_stubs.c`). Better with `categories=full`: there is no recompiler change, but the code that runs a sprite's frame (`exec_sprite_frame`, `tag.c`) is shared with AVM2, and I ran only a handful of AVM2 rows. Before = clean master `b0b826f6`, after = the patch on it, same box; the delivered tree is merged with `d914961c`.

**New files** (in the patch): `regression/avm1_gc_before_first_property/`, `regression/avm1_object_proto_array_receiver/`, `regression/avm1_root_place_after_loaded_movie/` (generator, SWFs, `test.toml`, `output.txt` each) and three lines in the regression `README.md`.
**New files** (beside this report, not in the patch): `w5-memory-faults/` with `asan_twice.py`, `asan_summary.py` (the sweep), `bench_gen.py`, `order_gen.py` (`for..in`), `probe_receivers/create_test_swf.py` (Flash probe).
**Changed:** `action.c`, `avm1_amf.c`, `action.h`, `swf.h`, `swf.c`, `swf_core.c`, `tag.c`, `tag_stubs.c`.

## Verdicts

1. **`Object.prototype` methods on an array: fixed, and wider than reported.** `isPropertyEnumerable`, `watch`, `unwatch` and `addProperty` all walked an array as an object, and `valueOf.call(array)` returned it tagged as an object. `hasOwnProperty` was safe except inside an array callback, where it could take an object for an array. Functions and clips were memory-safe, but `valueOf.call(function or clip)` did not return its receiver; that is fixed too.
2. **A collection before the first property read: shown at the normal rate and fixed.** The movie the earlier report describes reads freed memory on master in 5 places, and **crashes** in the graphics build.
3. **`avm1/issue_2870`: fixed, and the brief's place was only the symptom.** The bad matrix came from a wrong table, not from a freed one: after a loaded movie had run, **the root's own clips were placed with the loaded movie's matrices**. This is a visible bug on master: in the new fixture a root clip placed at (100, 40) reads `_x` 2, `_y` 2.
4. **`stackscope`: fixed for every reader**, not only `actionSetVariable`: the VM stack now has one spare "undefined" slot at its end.
5. **The leaked constant: fixed, and there were three kinds.** The first constant, the **last** one, and **every** constant of a loaded movie were copied again at each push (the first two measured, the third from reading the code: those ids are past the end of the cache). The earlier report said a renumbering in the recompiler was needed; it is not.
6. **`for..in` is linear.** 3,200 properties: 13.6 times fewer instructions. The order is unchanged.
7. **AddressSanitizer sweep: clean.** 645 AVM1 rows, two runs each, no-graphics. Clean master has faults in 11 rows, all from the faults above; the patched tree has none. There is nothing left to list.
8. **Expected flips: none** on existing rows, on either axis. The three new fixtures should pass.

## 1. What was wrong and what changed

- **Receivers** (`action.c`, `nativeThisArray`): a native gets a bare pointer. The kind is now read from the `this` stack first and from `g_call_this_type` only when that says nothing, since the tag stays "array" while an array native calls back into script. The array arms use `arr->props`.
- **Collector** (`nativeFuncRemember` in `setupNativeFuncOwnProps`): every native function that gets a property bag is now a root from that moment. I also added three prototype or node singletons that only C variables held (`FileReference`, the XML prototype node, `SharedObject`). Holding the collector back until `_global` exists was rejected: a movie without script would then never collect.
- **Matrix table** (`g_active_transform_data`): four places switched to the loaded movie's table and restored the old one only `if (saved != NULL)`. NULL is the root's own value, so it was never restored. They now restore whenever they switched.
- **That alone was not enough.** A loaded movie's buttons change state, and its sprites advance, from the root's passes; they had worked only because the child's table was left on (my first version made `regression/avm1_loaded_movie_input` read outside the root's table, which the sweep caught). A sprite now records the table of the movie that defined it, as a button already did, and its frames and states always run with that table (`ng_charTransformData`, `run_char_frame`). `attachMovie` uses the same lookup.
- **A loaded movie that unloads itself inside its own frame** left its display list, SWF version, `_global`, context and `quit_swf` active for the parent (`actionAdvancePlayingLevels`, an early `continue`). It now goes through the same restore as every other case. Found by reading; no row shows it.
- **Stack** (`avm1StackAlloc`): one guard slot of 24 bytes; the in-place converters leave it alone.
- **Constants** (`constStrU16`): a constant that the id-indexed cache cannot hold is cached by its address. Only `PUSH_STR_ID`, which only generated code uses, takes this path, so dynamic strings are untouched.
- **`for..in`** (`enumeratedSlot`): the list of seen names is a hash set, folded for case in the hash and compared as before. The second linear search, over `_root`'s properties for each timeline variable, is a hashed lookup now.
- **Small bug on the way:** a length of 19 where `isPropertyEnumerable` has 20 letters, so a clip of a registered class that bypasses `MovieClip.prototype` never matched it.

## 2. Headline rows

"Faults" = distinct AddressSanitizer reports (no-graphics, `-O1`), each binary run twice: as graded, and with a collection and a clip sweep before every frame.

| row | trace, no-graphics: before → after | trace, graphics: before → after | faults: before → after |
|---|---|---|---|
| `from_gnash/actionscript.all/argstest-v6`, `-v7` | pass → pass | pass → pass | 3 each, stops the run → 0 |
| `from_gnash/actionscript.all/argstest-v8` | ruffle_matched → same | ruffle_matched → same | 3, stops the run → 0 |
| `regression/avm1_native_residue_probe_swf6`, `_swf8` | pass → pass | pass → pass | 4 each, stops the run → 0 |
| `avm1/issue_2870` | pass → pass | pass → pass | 4 → 0 |
| `from_gnash/misc-swfc.all/stackscope` | pass → pass | pass → pass | 6 → 0 |
| `avm1/text_blocks_clicks` | pass → pass | pass → pass | 5 → 0 |
| `avm1/loadvariables2` | pass → pass | pass → pass | 8 → 0 |
| `regression/avm1_textfield_x_bounds_offset` | pass → pass | pass → pass | 5 → 0 |
| `regression/avm1_rewind_instance_numbers_text` | pass → pass | pass → pass | 8 → 0 |
| `regression/avm1_loaded_movie_input`, `_buttons` | pass → pass | pass → pass | 0 → 0 |
| **new** `regression/avm1_gc_before_first_property` | pass (by luck) → pass | **segfault → pass** | 5 → 0 |
| **new** `regression/avm1_object_proto_array_receiver` | **segfault → pass** | **segfault → pass** | 4, stops the run → 0 |
| **new** `regression/avm1_root_place_after_loaded_movie` | **mismatch → pass** | **mismatch → pass** | 0 (wrong numbers from inside the child's table) → 0 |

The four rows with a collector fault (`text_blocks_clicks`, `loadvariables2`, `textfield_x_bounds_offset`, `rewind_instance_numbers_text`) show it only with a collection every frame; the new fixture shows it at the normal rate.
"After" is the delivered tree, merged with master `d914961c`: these rows were run on it in both modes and once more with AddressSanitizer.

## 3. Measurements

callgrind, `-O2`, no-graphics, one frame; 20 `for..in` walks over n properties, less the same movie without the walks.

| 20 walks over | | 200 | 800 | 3,200 | 200 to 800 | 800 to 3,200 |
|---|---|---|---|---|---|---|
| an object | before | 22,970,320 | 275,056,328 | 2,867,401,088 | 12.0 | 10.4 |
|  | after | 13,202,273 | 52,721,803 | 211,451,145 | 4.0 | 4.0 |
| an array | before | 13,024,813 | 52,062,468 | 209,834,697 | 4.0 | 4.0 |
|  | after | 11,101,452 | 44,332,574 | 179,262,730 | 4.0 | 4.0 |
| a clip | before | 21,959,069 | 271,249,529 | 2,848,867,643 | 12.4 | 10.5 |
|  | after | 12,249,979 | 49,062,069 | 196,965,969 | 4.0 | 4.0 |

- **Arrays:** their own keys never went through the list, so an array was linear already.
- **Order:** 16 random movies (`order_gen.py`; SWF 5 to 8; objects with a prototype chain, arrays, clips, `_root`; mixed case, hidden and deleted names) print byte-identical output before and after.
- **Leak:** 20,000 pushes of the first constant, with a loop counter that is the last one: valgrind "definitely lost" 2,280,170 bytes in 80,010 blocks before, 50 bytes in 5 blocks after. The movie also takes 46% fewer instructions (109.2M to 58.6M).

## 4. AddressSanitizer sweep

- **Rows:** 230 avm1, 223 gnash, 60 shumway and 132 regression rows, `-O1`, going on after a report. (`avm1/__framework__`, a helper directory and not a test, was in the list too and is not counted.)
- **Before:** 11 rows with faults, 7 of them in the run as graded. **After:** 0 rows in 1,290 runs, no crash.
- **Output:** identical in every row but the five that AddressSanitizer stopped on master; without it those five print the same before and after.
- **Limits:** no-graphics only, AVM1 only; leak checking was off; both legs are on `b0b826f6`. On the merged tree I ran the headline rows, not all 645.

## 5. Graphics gate

- **377 rows** in graphics mode (every AVM1 row with a second SWF beside it, plus the headline rows), clean master against the patch, comparing status, trace and picture checksums: **only the three new fixtures differ.** 55 of them are regression rows.
- **Pictures are thinly covered there:** only 9 of the 377 rows draw any (13 pictures, all identical), because few rows that load a movie have a picture to compare.
- **Render canary:** I ran every 23rd row of the standing list (17 rows, 14 pictures): no picture moved. I did not run the full list of about 1,000 rows; CI grades every picture.

## 6. EXPECTED-FLIP LEDGER

| axis | row | before → after |
|---|---|---|
| trace | every existing row | no change |
| trace | the three new fixtures | new → pass |
| pixel | every row | no change |

If a picture does move, look first for a root clip placed after a movie was loaded: it now uses its own matrix. No existing row moved, so there is no golden provenance to report; the goldens of the three fixtures are predicted.

## 7. Not done, and how to finish it

- **Full render canary and the full corpus:** the CI run, both modes.
- **Flash captures** for the three fixtures: see the requests below. If one differs, change its `output.txt`; the memory fixes do not depend on it.
- **Browser build:** not compiled here (`tag.c` and `tag_stubs.c` are shared with it). The Pages deploy builds it.

## 8. New unclaimed leads

1. **Filling an array with named keys is quadratic:** 3,200 keys cost 11.5 times as much as 800. `arrayTrackKey` (`object.c`) compares each new key with all earlier ones. A hash index beside `enum_keys` would do it, with the same order.
2. **`f.virt` after `Object.prototype.addProperty.call(f, ...)` on a function reads `undefined`** here instead of the getter's value.
3. **`mc.isPropertyEnumerable("foo")` is false** for an ordinary property of a clip, while `Object.prototype.isPropertyEnumerable.call(mc, "foo")` is true. `probe_receivers` asks Flash about both.

## LOCAL ORACLE REQUESTS

Flash Player 32, trace only, direct mode:
1. `regression/avm1_object_proto_array_receiver`: the golden is our output, predicted.
2. `regression/avm1_root_place_after_loaded_movie`: the numbers are the ones in the PlaceObject2 tags; the `hit` column is predicted.
3. `regression/avm1_gc_before_first_property`: predicted.
4. `w5-memory-faults/probe_receivers/create_test_swf.py` (writes `test.swf` beside itself): the wide form of 1, for leads 2 and 3. The SWF is not on the branch because `.gitignore` covers it there.
