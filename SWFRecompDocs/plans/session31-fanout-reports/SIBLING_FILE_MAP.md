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
