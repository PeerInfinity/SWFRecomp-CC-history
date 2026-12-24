# s31 sibling file map (who edits what; self-localize, name every function you touch)

All AVM1 slots share `SWFModernRuntime/src/actionmodern/action.c`: keep edits in small, named functions so patches stack.

| slot | files / functions |
|---|---|
| w1-avm1-amf0 | the AMF0 value encoder/decoder core (LocalConnection, NetConnection, SharedObject values), XML serialization exceptions |
| w1-shared-objects | `verify_output.py` (`[shared_objects]`, named subtests), LSO container + storage model, `SharedObject.getSize`, AVM2 `SharedObject.size` |
| w1-avm1-lazy-proto | **sole owner** of `setupNativeFuncOwnProps`, `scripts/gen_avm1_native_table.py` output and lazy accessor members; `XML.loaded/status`; TextField/MCL `_listeners`; nested button counters |
| w1-net-fileref | `allowNetworking` policy (AVM1 new, AVM2 drift), `LoadVars.send`, FileReference transfer; small `verify_output.py` edits outside the variant code |
| w1-bitmap-filters | BitmapData `generateFilterRect`, DisplacementMap components, `paletteMap`, copyPixels/compare/merge rounding, `beginFill` argument parsing (AVM1 + AVM2) |
| w1-avm2-transform | transform setters/getters and matrix storage/inverse (`avm2_display.c`, AVM1 rotation), `drawGraphicsData` |
| w1-avm2-classes | enum-string tables, qualified names, Date/RegExp/XMLList, Sprite/SimpleButton/Stage properties |
| w1-avm2-lifecycle | `avm2_display.c` `run_goto` / frame scripts / remove ops, Loader content root, AVM2 rm pool |
| w1-rm-avm1-gnash | `action.c` AVM1 builtins outside the native table: `new` sites at SWF5, array rules, super resolution, depth ranges, button duplicate, `builtin_asnative` |
| w1-version-gating | new functions only: a `min_swf` column and its lookup (no edit inside `setupNativeFuncOwnProps`) |
| w1-exec-order | `swf.c` / `swf_core.c` frame loops, `action_queue.c`, `tag.c` advance functions |
| w1-lowq-pixels | `render_webgpu.c` LOW paths, LOW glyph path in `tag.c`, recompiler glyph flattening |
| w1-fonts-embed | embedded-font lookup, `SWFRecomp/src` DefineFontInfo parsing |
| local browser ladder (if launched) | browser arms of `tagPlaceObject2` / `tagSetInstanceName` in `tag.c` / `tag_stubs.c` |

## Wave 2

| slot | files / functions |
|---|---|
| w2-init-action-order | recompiler `swf.cpp` DoInitAction emission; `tag.c` / `swf.c` / `swf_core.c` placement, init and goto replay; `ng_loopback_*` |
| w2-high-sample-bias | `render_webgpu.c` / `render_webgpu_web.c` HIGH vertex path, stroke builders, `render_canary_tests.txt`; no `action.c` edit except the AVM1 drawing close |
| w2-avm1-rows | `action.c`: `swapDepths` on levels, `Transform` / ColorTransform, BitmapData filters, `sandboxType` (both VMs); recompiler tag reader for the jump rows |
| w2-avm1-text | `action.c` TextSnapshot, embedded-font measuring and drawing per run (`ng_findEmbeddedFontId` callers), SWF5 string bytes (recompiler `escape_c_string`) |
| w2-avm2-display | `avm2_bitmap.c`, `avm2_display.c` graphics bounds and hit test, `rotationZ`, `getObjectsUnderPoint`, `avm2_filters.c` |
| w2-avm2-core | `avm2_array.c`, `avm2_number.c`, `avm2_xml.c`, `avm2_regexp.c`, `avm2_bytearray.c`, describeType in `avm2_globals.c`, recompiler ABC emission |
| w2-avm2-text | `avm2_text.c` only |
| w2-version-gating-land (after w1-avm1-lazy-proto lands) | the `min_swf` column and its lookup, native member tables |

## Wave 3 (2026-12-23)

| slot | files |
|---|---|
| w3-oracle-followups | `action.c` (TextSnapshot, SWF 5 strings, onConstruct), `avm2_text.c`, `tag.c` (`ng_rewind_take_instance_number`, `queue_placed_onconstruct`) |
| w3-low-residues | LOW arms of `render_webgpu.c`, `tag.c`, `avm2_display.c` |
| w3-high-residues | HIGH arms of `render_webgpu.c`, stroke staging, bitmap paint, video |
| still out from wave 2 | w2-avm2-display (`avm2_display.c`, `avm2_bitmap.c`), w2-version-gating-land (`action.c` member tables) |
| local `browser-load-slot` | browser arms of `tag.c` |
