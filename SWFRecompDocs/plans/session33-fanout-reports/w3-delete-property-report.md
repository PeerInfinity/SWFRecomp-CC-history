# w3-delete-property: deleting and re-ordering many properties or clips in one frame

**Status: final.** Needs `categories=full` and both modes: the patch touches AVM2 runtime code and no-graphics-only code (`tag_stubs.c`).

**New files** (not part of the patch): `w3-delete-property-gen.py` (benchmark movies) and `w3-delete-property-order-gen.py` (random movies that print an order), both beside this report. No new runtime file, no new fixture, no recompiler change.
**Changed:** `object.h`, `avm2_object.h`, `object.c`, `action.c`, `avm1_amf.c`, `date.c`, `math.c`, `tag_stubs.c`, `avm2_object.c`, `avm2_gc.c`, `avm2_function.c`, and two test harnesses that walk an object themselves.
⚠ **The patch holds two files outside the usual paths:** `ruffle-tests/tests/swfs/avm1/external_interface/test_harness.c` and `demos/runtime-swf/loadmovie_c_inspect/test_harness.c`. Without the first, `avm1/external_interface` no longer compiles.
The branch also holds the three `w2-clip-tables` report files, from that merge; they are not mine and not in the patch.

## Verdicts

1. **Property deletes (item 1): GO.** A delete now costs the same whatever the size of the object, and the `for..in` order is exactly what it was. Deleting 3,200 properties in one frame takes 5 times fewer instructions, and a queue of 3,200 properties 9 times fewer.
2. **The movie that removes and re-attaches every clip** now costs 4.0 times as much at 1,600 clips as at 400 (5.3 before), and 2.0 times as much again at 3,200, in all three builds.
3. **Depth swaps (item 2): the premise was wrong, but the fix still pays.** Swapping every clip in one frame was already linear at these sizes (3.9). Each swap did scan about 16,000 empty depths. It no longer does, and the movie costs less than half as much.
4. **Renaming every clip (item 2) was quadratic** (7.7 times the cost at 1,600) and is linear now, with 11 times fewer instructions at 3,200.
5. **AVM2 dynamic properties (item 3) were quadratic, and worse than AVM1**, even for plain writes without a delete. They are linear now: 19 to 100 times fewer instructions at 3,200.
6. **No change of behaviour found.** See section 4 for each check and its result.
7. **Expected flips: none**, on either axis.
8. **For siblings:** `ASObject.num_used` is gone. Use `num_live` for the number of properties, and `propNext` / `propPrev` with `num_slots` to walk. A patch that still says `num_used` stops compiling.

## 1. Instructions

callgrind, `-O2`, average per frame over ticks 5 and 6. "Before" is clean master (`97eb01fd`, which holds `w2-clip-tables`), "after" is the patch on it, on the same box. I started from `a41ad895` with `fanout/w2-clip-tables` merged in, and merged master when it had landed; the delivered tree is on `fb871270`.
"Graphics" is the CI graphics build with a no-op renderer; "browser arms" is the same without `OFFSCREEN_RENDER`, native. No Emscripten build was made. The two AVM2 rows and the AS3 write row ran in no-graphics only, because the no-op renderer lacks functions that AVM2 calls.

**No-graphics, per frame**

| movie | | 400 | 1,600 | 3,200 | ratio 400 to 1,600 | ratio 1,600 to 3,200 |
|---|---|---|---|---|---|---|
| every clip removed and attached again | before | 37,627,806 | 200,825,442 | 541,384,202 | 5.3 | 2.7 |
|  | after | 33,923,546 | 134,165,453 | 268,534,146 | 4.0 | 2.0 |
| set n properties, delete them in order | before | 12,623,280 | 100,631,630 | 340,351,727 | 8.0 | 3.4 |
|  | after | 8,750,667 | 33,465,065 | 66,622,446 | 3.8 | 2.0 |
| the same, last one first | before | 10,724,221 | 70,708,997 | 215,480,125 | 6.6 | 3.0 |
|  | after | 8,870,242 | 33,922,943 | 67,494,026 | 3.8 | 2.0 |
| n properties, oldest deleted and a new one added, n times | before | 16,620,592 | 164,144,409 | 597,135,524 | 9.9 | 3.6 |
|  | after | 8,419,876 | 32,190,149 | 64,119,185 | 3.8 | 2.0 |
| every second property deleted, `for..in`, added again | before | 9,913,868 | 69,500,874 | 231,486,148 | 7.0 | 3.3 |
|  | after | 7,800,009 | 34,463,195 | 87,236,315 | 4.4 | 2.5 |
| every clip gets another `_name` | before | 34,764,327 | 267,440,340 | 887,820,644 | 7.7 | 3.3 |
|  | after | 10,165,658 | 39,118,853 | 77,780,857 | 3.8 | 2.0 |
| every clip: `swapDepths(number)` | before | 20,882,751 | 81,959,536 | 163,680,613 | 3.9 | 2.0 |
|  | after | 9,214,859 | 35,293,584 | 70,359,389 | 3.8 | 2.0 |
| every clip: `swapDepths(clip)` | before | 25,345,832 | 99,822,395 | 199,483,796 | 3.9 | 2.0 |
|  | after | 11,816,363 | 45,719,857 | 91,306,370 | 3.9 | 2.0 |
| every clip to a free depth | before | 20,918,040 | 82,072,414 | 163,908,310 | 3.9 | 2.0 |
|  | after | 9,250,104 | 35,406,434 | 70,587,057 | 3.8 | 2.0 |
| AS3: set n properties, delete them | before | 14,518,002 | 127,712,955 | 682,187,411 | 8.8 | 5.3 |
|  | after | 1,534,192 | 6,074,382 | 12,385,850 | 4.0 | 2.0 |
| AS3: oldest deleted, a new one added | before | 23,425,779 | 320,231,988 | 1,267,949,788 | 13.7 | 4.0 |
|  | after | 1,570,240 | 6,140,562 | 12,480,254 | 3.9 | 2.0 |
| AS3: write n properties, no delete | before | 3,043,995 | 33,613,313 | 138,047,906 | 11.0 | 4.1 |
|  | after | 883,796 | 4,557,480 | 7,371,289 | 5.2 | 1.6 |

**Graphics, per frame**

| movie | | 400 | 1,600 | 3,200 | ratio 400 to 1,600 | ratio 1,600 to 3,200 |
|---|---|---|---|---|---|---|
| every clip removed and attached again | before | 38,576,868 | 203,814,440 | 547,410,531 | 5.3 | 2.7 |
|  | after | 34,716,009 | 137,465,015 | 273,532,974 | 4.0 | 2.0 |
| set n properties, delete them in order | before | 12,349,999 | 100,941,152 | 341,454,122 | 8.2 | 3.4 |
|  | after | 9,547,766 | 33,219,580 | 66,999,132 | 3.5 | 2.0 |
| the same, last one first | before | 10,571,657 | 71,095,482 | 216,093,944 | 6.7 | 3.0 |
|  | after | 8,162,186 | 35,693,194 | 67,830,700 | 4.4 | 1.9 |
| n properties, oldest deleted and a new one added, n times | before | 15,976,174 | 164,597,617 | 597,416,086 | 10.3 | 3.6 |
|  | after | 10,056,048 | 33,226,970 | 65,167,218 | 3.3 | 2.0 |
| every second property deleted, `for..in`, added again | before | 10,374,170 | 69,368,357 | 231,691,552 | 6.7 | 3.3 |
|  | after | 7,611,416 | 34,657,152 | 87,791,278 | 4.6 | 2.5 |
| every clip gets another `_name` | before | 36,227,234 | 271,995,438 | 896,416,689 | 7.5 | 3.3 |
|  | after | 11,664,678 | 43,568,906 | 85,387,388 | 3.7 | 2.0 |
| every clip: `swapDepths(number)` | before | 22,028,540 | 85,241,806 | 169,796,582 | 3.9 | 2.0 |
|  | after | 10,760,637 | 38,571,059 | 75,900,926 | 3.6 | 2.0 |
| every clip: `swapDepths(clip)` | before | 26,004,396 | 102,976,894 | 205,502,134 | 4.0 | 2.0 |
|  | after | 12,945,752 | 49,633,667 | 97,553,004 | 3.8 | 2.0 |
| every clip to a free depth | before | 22,051,572 | 85,174,619 | 169,773,579 | 3.9 | 2.0 |
|  | after | 10,323,011 | 38,475,396 | 76,358,846 | 3.7 | 2.0 |

**Browser arms, per frame**

| movie | | 400 | 1,600 | 3,200 | ratio 400 to 1,600 | ratio 1,600 to 3,200 |
|---|---|---|---|---|---|---|
| every clip removed and attached again | before | 38,428,969 | 202,346,136 | 543,334,218 | 5.3 | 2.7 |
|  | after | 34,626,950 | 135,620,144 | 270,549,026 | 3.9 | 2.0 |
| set n properties, delete them in order | before | 12,624,820 | 100,984,418 | 340,569,708 | 8.0 | 3.4 |
|  | after | 8,816,864 | 33,896,654 | 66,141,958 | 3.8 | 2.0 |
| the same, last one first | before | 10,880,952 | 71,104,120 | 215,385,981 | 6.5 | 3.0 |
|  | after | 9,333,883 | 34,197,292 | 68,208,165 | 3.7 | 2.0 |
| n properties, oldest deleted and a new one added, n times | before | 17,140,634 | 164,560,658 | 596,644,452 | 9.6 | 3.6 |
|  | after | 8,920,694 | 32,890,302 | 63,600,542 | 3.7 | 1.9 |
| every second property deleted, `for..in`, added again | before | 11,173,503 | 70,245,752 | 231,523,818 | 6.3 | 3.3 |
|  | after | 8,331,596 | 34,086,718 | 86,731,090 | 4.1 | 2.5 |
| every clip gets another `_name` | before | 44,724,167 | 408,939,566 | 1,448,983,310 | 9.1 | 3.5 |
|  | after | 11,313,200 | 42,314,142 | 84,697,140 | 3.7 | 2.0 |
| every clip: `swapDepths(number)` | before | 21,978,099 | 85,321,610 | 169,935,900 | 3.9 | 2.0 |
|  | after | 10,069,292 | 38,390,332 | 76,560,524 | 3.8 | 2.0 |
| every clip: `swapDepths(clip)` | before | 26,185,792 | 103,230,098 | 205,322,480 | 3.9 | 2.0 |
|  | after | 13,014,392 | 49,112,128 | 97,810,318 | 3.8 | 2.0 |
| every clip to a free depth | before | 22,206,592 | 85,320,652 | 170,772,220 | 3.8 | 2.0 |
|  | after | 10,345,548 | 39,431,516 | 76,469,543 | 3.8 | 1.9 |

- The AS3 write row is the average over ticks 9 to 48, because a garbage collection costs far more than a frame of this movie. That also explains its uneven ratios: over ticks 5 and 6, 1,600 properties looked dearer than 3,200.
- `for..in` over n properties is still quadratic by itself; that is the 2.5 in the `for..in` movie (lead 1).
- The browser rename figures "before" are higher than the other builds because `actionSetMember` there compared the new `_name` with every clip in the table.

**The movies of `w2-clip-tables`, no-graphics, per frame** (400 / 1,600), to look for a slowdown:

| movie | before | after |
|---|---|---|
| timeline sprites, 2 deep | 1,082,227 / 4,306,788 | 1,082,227 / 4,306,788 |
| the same, unnamed | 1,173,734 / 4,724,394 | 1,173,734 / 4,724,394 |
| `attachMovie`, playing | 1,865,442 / 7,395,382 | 1,865,444 / 7,395,384 |
| `attachMovie`, one frame | 1,326,442 / 5,258,582 | 1,326,444 / 5,258,584 |
| `attachMovie` + `onEnterFrame` | 4,800,766 / 19,124,720 | 4,830,368 / 19,243,122 |
| every holder re-placed each frame | 18,930,681 / 78,217,039 | 18,931,550 / 78,220,539 |
| every clip attached again each frame | 22,296,387 / 87,563,206 | 22,303,594 / 87,592,012 |
| goto back over that many clones | 1,506,369 / 4,891,560 | 1,507,803 / 4,892,994 |
| AVM2 sprites with a listener | 475,310 / 1,879,704 | 475,304 / 1,879,706 |

The largest rise is 0.6 % (`onEnterFrame` on each clip; it is spread over `setProperty`, `findPropertySlot` and `releaseObject`, which now test for holes).

## 2. How it works

**The walks over `properties`** decided the design. There are 77 plain forward walks (75 in `action.c`, one each in `math.c` and `avm1_amf.c`), 8 in `object.c`, about 6 reverse or special ones, and 9 places that take the last slot. None of them needs the array to be dense; they need the order and a way to step over a gap. Two places in `action.c` move properties themselves; they close the holes first.

**Delete leaves a hole** (`object.c`).
- A deleted slot gets the name NULL. The hash index loses only that entry. No other property moves, so the order is the old one by construction.
- `propNext` and `propPrev` step over holes, and every walk uses them. The last slot in use is never a hole, so "the last property" stays one read.
- Holes are closed when the array is full and at least a quarter of it is holes, instead of growing it. That is the one moment when pointers into the array were already lost before, so no caller can notice.
- An object below 32 slots without a hole deletes as before.
- `num_used` was renamed, so the compiler found every use in the runtime. A search of the whole repository then found the two test harnesses.

**Clips** (`tag_stubs.c`, `action.c`). `ng_updateDisplayDepth`, `ng_swapDisplayDepths` and `ng_renameDisplayEntry` find an entry through `clipIndexNamedEntry`, and the clips of an entry through the chains of `w2-clip-tables`. The check for a taken `_name`, `swapDepths("path")` and the update of `_target` in children use the chains too.

**AVM2** (`avm2_object.c`). The linked list of dynamic properties, its order and its dead entries are unchanged. When a search passes 32 entries, the object gets a hash index beside the list. It also remembers the last integer key at the front, where the next new integer key goes. The garbage collector drops the index when it takes dead entries out. `Avm2Object` grows from 208 to 216 bytes and still fits its 256-byte block.

**Self-checks**, through `SWFRECOMP_EXTRA_DEFINES`:
- `-DSWF_PROP_HOLES_VERIFY=1` puts a hole before every new property of every object, and never closes one. Its name is a poison address, so a walk that forgets to skip crashes. `=2` does the same but closes holes as usual.
- `-DAVM2_DYN_INDEX_VERIFY` gives every AVM2 object an index, compares each answer with a walk of the list and aborts on a difference.

**Two things that differ, both outside any row I know of:**
- An object that once held many properties and lost nearly all of them keeps its array until something is added, so a walk over it costs as much as before the deletes.
- The LoadVars senders walk backwards and can run a getter. If that getter deletes other properties of an object with 32 slots or more, the old shift made the walk see one property twice. Now it does not.

**What the browser reaches:** all of it. The browser `#ifdef` arms of `tag_stubs.c` and `action.c` were compiled with gcc for the benchmarks, not with Emscripten.

## 3. What is left

Nothing of the task. Lead 1 is the next quadratic piece in the same movies.

## 4. Checks

Every comparison is by md5 against clean master on the same box: raw traces, statuses and pictures. For the gate runs the generated C was compiled at `-O0` in both legs, to save time; the runtime kept its normal flags. Upstream Ruffle corpus: `3901ab5e47c4b2e0d42abd686c3efa995754fad6`.

**The gate** is every row of `avm1`, `avm2`, `from_gnash`, `from_shumway`, `regression`, `timeline` and `visual` whose generated C deletes a property, enumerates, calls `ASSetPropFlags`, `swapDepths`, `removeMovieClip`, `duplicateMovieClip` or `unloadMovie`, writes `_name`, uses LoadVars or SharedObject, or uses a Dictionary: 1,110 rows.

| check | tree | rows | result |
|---|---|---|---|
| Gate, no-graphics | on `97eb01fd` | 1,110 | all traces equal |
| Gate, graphics | on `97eb01fd` | 1,110 | all traces and 89 pictures equal |
| AddressSanitizer, a hole before every property, both index checks; no-graphics | on `97eb01fd` | 1,110 | 1,104 clean and equal to clean master without them; 6 stopped by faults of master (below) |
| AddressSanitizer, the same but holes closed as usual; graphics | on `97eb01fd` | 1,110 | the same 6 stopped; all other traces and pictures equal |
| The 6 stopped rows with the self-checks, no AddressSanitizer, no-graphics | on `97eb01fd` | 6 | all equal |
| Render canary rows not in the gate, graphics | on `97eb01fd` | 254 | all traces and 317 pictures equal |
| Random order movies: clean master, the patch, and the patch with each self-check | on `97eb01fd` | 42 movies | all four traces equal |
| The same | merged on `fb871270` | 10 movies | all equal |
| Headline rows and the rows with a test harness, both modes | merged on `fb871270` | 88 | all equal |

- **The 6 stopped rows** stop on clean master with AddressSanitizer too, in the same function. `argstest-v6`, `-v7`, `-v8` and `avm1_native_residue_probe_swf6`, `_swf8` read past an array in `isPropertyEnumerable` (lead 2). `avm1/movieclip_depth_methods` asks for an allocation of about 1,000 GB.
- **Order after a delete and an insert:** the random movies set, delete, re-insert, hide and enumerate properties of a plain object, an array, a function, an instance and a clip (SWF 5 to 8). The AVM2 ones use string, integer, negative, fraction and object keys on an Object and a Dictionary, with a delete inside `for..in`. The clip ones mix `swapDepths`, `_name`, `removeMovieClip`, `attachMovie` and `duplicateMovieClip`, with duplicate names. They compare two builds of the runtime; they say nothing about Flash.
- Leak reports were off for AddressSanitizer.
- I ran the canary's rows with my own loop, not with `render_canary.py`. Eight of its rows are in suites I did not download, such as `text`, `fonts` and `stage3d`.
- 187 of the 266 `regression` rows that match a wider search are in the gate, and the canary adds more. The rest of that suite was not run.
- `avm1/external_interface` was not in the gate, because its walk is in its test harness. It would have stopped compiling. A search for the old field name found it; it passes in both modes with the harness changed.

**Not run:** a real browser build, the real renderer under callgrind, the full suites, and the demo whose harness I changed (`loadmovie_c_inspect`; its harness passes a gcc syntax check).

## Before and after, headline rows

Clean master `fb871270` against the delivered tree, no-graphics / graphics.

| row | before | after |
|---|---|---|
| `avm1/array_enumerate` | pass / pass | pass / pass |
| `avm1/as_set_prop_flags` | pass / pass | pass / pass |
| `avm1/as_set_prop_flags_version` | pass / pass | pass / pass |
| `avm1/as_set_prop_flags_version_swf5` | pass / pass | pass / pass |
| `avm1/as_set_prop_flags_version_swf6` | pass / pass | pass / pass |
| `avm1/as_set_prop_flags_version_swf7` | pass / pass | pass / pass |
| `avm1/as_set_prop_flags_version_swf8` | pass / pass | pass / pass |
| `avm1/as_set_prop_flags_version_swf9` | pass / pass | pass / pass |
| `avm1/delete` | pass / pass | pass / pass |
| `avm1/delete2` | pass / pass | pass / pass |
| `avm1/enumerate` | pass / pass | pass / pass |
| `avm1/external_interface` | pass / pass | pass / pass |
| `avm1/global_proto_decls_delete` | ruffle_matched / ruffle_matched | ruffle_matched / ruffle_matched |
| `avm1/loadvars_tostring` | pass / pass | pass / pass |
| `avm1/movieclip_depth_methods` | pass / pass | pass / pass |
| `avm1/new_object_enumerate` | pass / pass | pass / pass |
| `avm1/prototype_delete` | pass / pass | pass / pass |
| `avm1/prototype_enumerate` | pass / pass | pass / pass |
| `avm1/rewind_depth` | pass / pass | pass / pass |
| `avm1/shared_object` | pass / pass | pass / pass |
| `avm1/stage_object_enumerate` | pass / pass | pass / pass |
| `avm1/xml_attributes_read` | pass / pass | pass / pass |
| `avm1/xml_getbytes` | pass / pass | pass / pass |
| `avm1/xml_idmap` | pass / pass | pass / pass |
| `avm1/xml_inspect_createmethods` | pass / pass | pass / pass |
| `avm1/xml_inspect_doctype` | pass / pass | pass / pass |
| `avm1/xml_inspect_parsexml` | pass / pass | pass / pass |
| `avm1/xml_inspect_xmldecl` | pass / pass | pass / pass |
| `avm1/xml_loaded` | pass / pass | pass / pass |
| `avm1/xml_prototype_lazy` | pass / pass | pass / pass |
| `avm1/xml_reparenting` | pass / pass | pass / pass |
| `avm1/xml_socket` | pass / pass | pass / pass |
| `avm1/xml_socket_close_in_handler` | pass / pass | pass / pass |
| `avm1/xml_socket_connect_null` | pass / pass | pass / pass |
| `avm1/xml_socket_on_data` | pass / pass | pass / pass |
| `avm1/xml_socket_segmented` | pass / pass | pass / pass |
| `avm1/xml_stringification_error_stops_later_attribute_conversions` | pass / pass | pass / pass |
| `avm1/xml_unescaping` | pass / pass | pass / pass |
| `avm1/xmlnode_proto` | pass / pass | pass / pass |
| `avm2/array_delete` | pass / pass | pass / pass |
| `avm2/array_enumeration` | pass / pass | pass / pass |
| `avm2/array_enumeration_elements` | pass / pass | pass / pass |
| `avm2/class_enumeration` | pass / pass | pass / pass |
| `avm2/dictionary_delete` | pass / pass | pass / pass |
| `avm2/dictionary_foreach` | pass / pass | pass / pass |
| `avm2/dictionary_in` | pass / pass | pass / pass |
| `avm2/dictionary_iter_modify` | pass / pass | pass / pass |
| `avm2/dictionary_weak_keys` | pass / pass | pass / pass |
| `avm2/external_interface` | pass / pass | pass / pass |
| `avm2/object_enumeration` | pass / pass | pass / pass |
| `avm2/property_is_enumerable_reset` | pass / pass | pass / pass |
| `avm2/proxy_enumeration` | pass / pass | pass / pass |
| `avm2/qname_enumeration` | pass / pass | pass / pass |
| `avm2/xml_delete` | pass / pass | pass / pass |
| `from_gnash/actionscript.all/ASnative-v8` | pass / pass | pass / pass |
| `from_gnash/actionscript.all/Inheritance-v8` | ruffle_matched / ruffle_matched | ruffle_matched / ruffle_matched |
| `from_gnash/actionscript.all/MovieClip-v6` | pass / pass | pass / pass |
| `from_gnash/actionscript.all/Object-v6` | pass / pass | pass / pass |
| `from_gnash/actionscript.all/Object-v7` | pass / pass | pass / pass |
| `from_gnash/actionscript.all/Object-v8` | pass / pass | pass / pass |
| `from_gnash/actionscript.all/argstest-v6` | ruffle_matched / ruffle_matched | ruffle_matched / ruffle_matched |
| `from_gnash/actionscript.all/argstest-v7` | ruffle_matched / ruffle_matched | ruffle_matched / ruffle_matched |
| `from_gnash/actionscript.all/argstest-v8` | ruffle_matched / ruffle_matched | ruffle_matched / ruffle_matched |
| `from_gnash/actionscript.all/enumerate-v5` | pass / pass | pass / pass |
| `from_gnash/actionscript.all/enumerate-v6` | pass / pass | pass / pass |
| `from_gnash/actionscript.all/enumerate-v7` | pass / pass | pass / pass |
| `from_gnash/actionscript.all/enumerate-v8` | pass / pass | pass / pass |
| `regression/avm1_clone_depth_overflow` | pass / pass | pass / pass |
| `regression/avm1_clone_depth_removed_reuse` | pass / pass | pass / pass |
| `regression/avm1_display_prop_coercion` | pass / pass | pass / pass |
| `regression/avm1_exec_order_attached_selfremove` | pass / pass | pass / pass |
| `regression/avm1_native_residue_probe_swf5` | pass / pass | pass / pass |
| `regression/avm1_native_residue_probe_swf6` | pass / pass | pass / pass |
| `regression/avm1_native_residue_probe_swf8` | pass / pass | pass / pass |
| `regression/avm1_nested_child_swapdepths_remove` | pass / pass | pass / pass |
| `regression/avm1_remove_place_clip_actions` | pass / pass | pass / pass |
| `regression/avm1_remove_place_rename_pending_unload` | pass / pass | pass / pass |
| `regression/avm1_remove_same_name_other_parent` | pass / pass | pass / pass |
| `regression/avm1_removed_clip_dprops_gc` | pass / pass | pass / pass |
| `regression/avm1_swapdepths_remove_clipevent_unload` | pass / pass | pass / pass |
| `regression/avm1_textfield_delete_native_v6` | pass / pass | pass / pass |
| `regression/avm1_textfield_delete_native_v8` | pass / pass | pass / pass |
| `regression/avm2_gc_dynprop_tombstone_purge` | pass / pass | pass / pass |
| `regression/ctor_before_first_call_locals` | pass / pass | pass / pass |
| `regression/ei_closure_scope_order` | pass / pass | pass / pass |
| `regression/ei_cross_swf_version` | pass / pass | pass / pass |
| `regression/ei_mc_this_receiver` | pass / pass | pass / pass |
| `regression/ei_type1_args` | pass / pass | pass / pass |

`ruffle_matched` rows have that status on clean master too.

## EXPECTED-FLIP LEDGER

| axis | rows |
|---|---|
| trace | none |
| pixels | none |

## New unclaimed leads

1. **AVM1 `for..in` is quadratic by itself.** `isPropertyEnumerated` (`action.c`) compares each name with every name already seen, to drop duplicates along the prototype chain. At 3,200 properties it is the largest part of the `for..in` movie. A small hash set would do; the order does not depend on it. SWF 6 and below compare without case.
2. **`isPropertyEnumerable` on an array reads out of bounds.** `builtin_object_isPropertyEnumerable` (`action.c`) treats `this` as an `ASObject` even when it is an `ASArray`. AddressSanitizer reports it on clean master in the five rows named in section 4.
3. `avm1/movieclip_depth_methods` makes `ng_updateDisplayDepth` allocate a table for a depth in the thousands of millions. It works only because the memory is never touched.

## LOCAL ORACLE REQUESTS

none
