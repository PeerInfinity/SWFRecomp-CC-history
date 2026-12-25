# Session 32, interim 1: what is expected to move

Baseline: graphics `51635935908` (`40a32b3cb`), pixels `51580925053`. Written before the run; one line per landing.

| slot | state | trace | images | notes |
|---|---|---|---|---|
| seven LOW goldens (`62e00abbc`) | landed | none | 0 moves, all seven stay failing | counts change: graded against Flash now |
| w1-device-text | landed `9a7b3b751`, after interim 1 started: graded by interim 2 | +3 (`device_font_no_ink`, `edittext_device_transform_metrics`, `_negative`) | +1 (`avm2/bitmapdata_draw`) | `visual/fonts/device-font` still fails, further from Ruffle's render and closer to Flash (3,532 to 3,326 px). Needs `categories=full` |
| w1-global-builders | HELD: the worker's regression check was still running when its report arrived | +1 pass (`global_proto_decls`), `global_proto_decls_delete` mismatch to `ruffle_matched` | none | gnash `argstest-v6/v7/v8` still fail, with far fewer lines. Ordinary movies start 2% slower in instructions (6.147 M to 6.270 M). `trace` called through a variable now prints nothing: check rows for lost lines. No graphics run yet |
| w1-gnash-core (first state) | was HELD: its checks were still running at delivery | +2 by code (`avm1/date`, gnash `XML-v8`); +5 with test settings and golden fixes (`Date-v5` to `-v8`, `NetStream-SquareTest`); +1 new regression row | none expected | touches `swf_core.c`: also run no-graphics. `loadMovieTest` (+1) stays OUT: its golden fix has no Flash capture, and our rule asks for one |
| w1-platform-rows | landed `7cc335fb4`, `categories=full` | +3: gnash `MovieClipLoader-v7`, `-v8`, `avm2/uncaught_errors_stringified` | none expected | 58 single tests run by the worker, none worse. The maintainer ruled on its two questions the same day: next row |
| w1-avm2-loaders step 1 | landed `3b6a705a8`, after interim 1 started: graded by interim 2 | +3: `LoaderTest`, `avm2/loader_events_2`, shumway `loader-events` | none (7 rows compared) | `categories=full`. Step 2 (`w1-avm2-loaders-step2.patch`, +2 and 3 lost) stays OUT: see `wave-1-captures/README.md` #11 |
| w1-lowq-caps | landed `8779dea5e` | +1 new row (`regression/lowq_cap_probe`) | +1 (`visual/simple_shapes/layers`), +1 new row, no loss | 380 LOW images compared by the worker: 7 changed. 187 HIGH images identical. Budgets of `lowq_{cap,join,stroke,tsnap_tie}_probe` are exact: measure them again after w1-lowq-curves and w1-lowq-scenes land |
| host batch | landed `6d130077c` (ruling of the maintainer, 2026-12-24) | +17: gnash `Camera-v6..8`, `Microphone-v6..8`, `Math-v5..8`, `ASnative-v5..8`, avmplus `Number/cos`, `avm2/error_1034_debug_string`, `avm2/soundchannel_soundcomplete` | none | the sound row can pass in graphics mode only |

**Interim 1 run:** `51656490938` at `6d130077c`, graphics, `full`, `images=true`. It grades the landed rows above only. Expected: trace +20 and one new row (5,295 rows, 5,085 pass); images +1 and one new passing row; no loss.

**Result (2026-12-24): INCOMPLETE, not merged into master.** Shards 3 and 4 ran into the 30-minute limit of their AVM2 step, so 94 `avm2` rows and 30 `avm2` pictures were not graded. Cause: `7cc335fb4` made `action.c` read `SWF_ONDISK_SIZE`, which differs per test, so ccache missed on it for every test (mean compile 9 s to 27 s).
Everything that ran is ledger-exact: +20 trace, one new row, no loss; pictures +2 (`layers`, and `from_shumway/acid/acid-blend`, whose golden is Flash's now), no loss. Interim 2 compares with the baseline above, not with this run.

### Landed after interim 1 started (graded by interim 2)

| slot | state | trace | images | notes |
|---|---|---|---|---|
| w1-gnash-textfield | landed `b91f8341e` | +6: gnash `TextField-v6`, `-v7`, `-v8` and their `__fp13` rows | none | the other 9 variant rows record older players. The caret width is fitted to two values: capture 16 tests it |
| w1-bitmap-edges | landed `2e76e750f` | +6 new rows (`avm1_loaded_image_{high,low}`, `avm2_turned_bitmap_{high,low}`, `avm1_bitmap_keep`, `avm2_bitmap_keep`) | +1 (`acid-image`), +6 new rows, no loss | needs `images=true`, `full`, AND no-graphics (`verify_output.py` now passes the LOW quality to those builds). The two `bitmap_keep` pictures are computed, not captured: captures 17 and 18 |
| w1-avm1-target-paths | landed `a3b285c0c` | +3: `avm1/target_paths/swf5`, `swf6`, `avm1/set_property_values/swf4` | none (80 renders identical) | watch for one extra line `Parameters of primitive types...` in rows the worker did not run |
| w1-lowq-curves | landed `78f2c0adc` | +3 new rows | +12: `heavy_tesselation`, `overlaps`, `masks`, `masks_equal_clipdepth`, `acid-shapes-testing`, `acid-gradient-2`, `MaskTest`, `doubleAndRegister`, `displayobject_opaque_background`, `loader_loadbytes_events`, `mouse_pick_dobj_mask`, `mouse_pick_non_interactive_dobj_mask`; +3 new rows; no loss | `lowq_{cap,curve,join,stroke}_probe` budgets are 0 now |
| w1-avm1-captured-rules | landed `b66ec1fbf` | +15 new rows, no existing row moves | none | `swf_core.c`: also run no-graphics. If that leg moves a looping movie, suspect the loop change |
| w1-3d-objects | landed `b1cb496b7` | +3 new rows | +2 new rows, and `avm2/graphics_draw_path` passes locally together with w1-lowq-curves | `categories=full`. CI budgets may need a few channels more |
| golden fix | landed `65b1b15ef` | +1: `from_shumway/flash_net_SharedObject` | none | checked locally |
| w1-gnash-input | landed `a52a823fe` | +4: gnash `key_event_test`, `PrototypeEventListeners`, `DragDropTest`, `avm1/edittext_onscroller`; **one priced loss**, `PrototypeEventListeners__fp10` (records Flash 10) | none | `categories=full`. `ButtonEventsTest` lacks three trailing blanks in its golden and would pass with them; no Flash capture can reach those lines, so no golden fix |
| w1-gnash-core | landed `e25750134` with six golden entries | +7: `avm1/date`, gnash `XML-v8`, `Date-v5` to `-v8`, `NetStream-SquareTest`; +4 new rows (`avm1_date_casts_us_pacific`, `avm1_two_loads_swf{6,7,8}`) | none | `LoadVars` follows the same rule as `XML` at SWF 8 (capture 7), added by the coordinator. `loadMovieTest` stays out. Also run no-graphics. Its render canary had not reported when it landed |
| w1-avm2-small | landed `f774a5165` with two golden entries (both RULED or captured) | +6: `avm2/{blend_transform, dictionary_weak_keys, primitive_bound_methods, coerce_to_primitive_side_effects_with_nulls, array_sort_swf10_64bit}`, shumway `acid/acid-text-x`; pictures +2: `swf/define_shape_style_count/{swf1, swf2}` `output.fp32` | none | Needs `categories=full` and images. `array_sort_swf10_32bit` stays pass through its setting; `acid-text-x` picture 591 -> 594 channels, fails before and after |
| w1-global-builders | landed `b2dad8083` | +1: `avm1/global_proto_decls`; `global_proto_decls_delete` mismatch to `ruffle_matched` | none | `argstest-v8` 142 differing lines locally (2,288 before). Watch for rows that lose a line printed by `trace` called as a value |
| compile speed | landed `66ee80c7f` | none | none | mean compile per test should be at or below the baseline's 9 s |

**Interim 2 runs:** graphics `51676468519` (`full`, `images=true`) and no-graphics `51676479877` (`full`), both at `b2dad8083`. They grade everything above, the rows of interim 1 included. Compare with `40a32b3cb` (trace) and `a8e8fc22b` (pictures). Not included: w1-lowq-scenes, wave 2.

**Interim 2 result: both runs done, merged into master as `3e5f3dcb7`** (results `bff1a4ca5` graphics, `8452b8708` no-graphics).

| axis | baseline | interim 2 | lost |
|---|---|---|---|
| trace, graphics | 5,064 of 5,294 | **5,148 of 5,326** (97 ruffle_matched, 81 mismatch) | 2 |
| trace, no-graphics | 5,062 of 5,294 | **5,146 of 5,326** (97, 83) | the same 2 |
| pictures | 621 pass | **640 pass**, 110 fail | 0 |

54 old rows newly pass and all 32 new rows pass. The two losses: `PrototypeEventListeners__fp10` (priced: we match Flash 32) and
`avm1/netconnection_deserialize_amf0/array_constructor_unavailable` (`b2dad8083` gave the native chain to arrays made while `_global.Array` is replaced; fixed in `80712f8dc`,
the row passes locally again). The modes differ in `audio/aac` and `avm2/audio_computespectrum` only, as before (graphics passes both). Time: 47 minutes, 102 for the baseline.
Row lists: `interim-baseline-graphics.json`, `interim-2-graphics.json`, `interim-baseline-no-graphics.json`, `interim-2-no-graphics.json` here.

### Landed after interim 2 started (graded by interim 3)

| slot | state | trace | images | notes |
|---|---|---|---|---|
| browser-path-resolvers | `4881b9bb2`, `35b262efc` | none | none | browser-only code and the oracle tool; its own check says native preprocessed code is unchanged |
| w2-avm1-media | landed with six golden entries (RULED) | +3: gnash `Stage-v6`, `-v7`, `-v8`; +3 new rows (`avm1_netstream_seek`, `avm1_date_clock_changes`, `avm2_date_clock_changes`) | none | `categories=full`. The coordinator replaced the worker's computed AVM2 date fixture by two Flash tables. Left for wave 3: `Seek.Complete` and `Buffer.Full` after valid seeks, `avm1/netstream_seek_flv` golden (needs a Windows capture) |
| array fix | `80712f8dc` | +1 against interim 2: `array_constructor_unavailable` back to pass | none | |
| w2-avm1-paths | `0f231fa4c` | +1 `avm1/external_interface_monkeypatch`; +2 new rows (`avm1_target_path_rules`, `avm1_swf4_scale`) | none | |
| browser-path-resolvers, drag | `966510082` | +1 new row (`avm1_drag_pick_up_again`) | none | touches `tag_stubs.c`: interim 3 needs the no-graphics run |
| w2-avm1-paths step 2 (`eval` line) and five goldens (RULED for four; `path_format_test` by the two-platform rule) | `069b39ee3` | +1 `avm1/asnative_instrument`; +1 new row (`avm1_eval_path_primitive`); `getvariable-v6..8` and `path_format_test` stay pass | none | the `getvariable-v6..8__fp9` rows failed before and still fail |

| w2-gradients | `cb009077e` | +1 `GradientFillTest__fp9` | +1 `visual/drawing_api/gradient_focal_point` | `categories=full`; the recompiler lost only unused functions |
| w2-avm2-rules | `2e8066558` (rebased) | +7 new rows, no old row moves | none | `categories=full` |
| w2-lowq-strokes | `ac363c83e` | +5 new rows | +3: `avm2/graphics_simple_shapes`, `avm2/graphics_gradients`, `from_shumway/acid/acid-stroke-0`; +5 new rows | two passing HIGH pictures change bytes |

**Interim 3 runs:** graphics `51687788704` (`full`, `images=true`) and no-graphics `51687791066` (`full`), both at `ac363c83e`. Expected against interim 2: trace +7 on old rows and 19 new rows, so
**5,174 of 5,345**; pictures 640 + 4 + 5 new = **649**. No loss expected.

**Interim 3 result: both runs done, merged into master.** Row lists: `interim-3-graphics.json`, `interim-3-no-graphics.json` here.

| axis | interim 2 | interim 3 | lost |
|---|---|---|---|
| trace, graphics | 5,148 of 5,326 | **5,173 of 5,345** (93 ruffle_matched, 79 mismatch) | 1 |
| trace, no-graphics | 5,146 of 5,326 | **5,171 of 5,345** (93, 81) | the same 1 |
| pictures | 640 pass, 110 fail | **649 pass**, 106 fail | 0 |

The loss: `avm1/get_variable_in_scope` prints the "Parameters of primitive types" line since `069b39ee3`; its golden does not have it. A Flash capture decides between the golden and our rule.

### Landed after interim 3 started (graded by interim 4)

| slot | state | trace | images | notes |
|---|---|---|---|---|
| Flash captures of w2-avm2-rules | Timer frames, OVERLAY on a transparent source, compiled weak-keys fixture | +2 new rows (`avm2_timer_stack_trace`, `avm2_blend_transparent_ends`) | none | `categories=full` |

### Interim 4 (graded together; base = interim 3, `ac363c83e`)

Interim 3: graphics 5,173 of 5,345 pass (93 rm, 79 mismatch); no-graphics 5,171 (93, 81); pictures 649 pass, 106 fail. One trace loss, `avm1/get_variable_in_scope`.

| Slot | Commit | Expected trace | Expected pictures | Notes |
|---|---|---|---|---|
| w2-embedded-text | `ff5d1ff5c` | +4: gnash `TextFormat-v7`, `-v8`, `avm2/edittext_device_transform_layout`, `from_shumway/flash_text_TextField2`; +3 new rows | new `avm1_textfield_layout_v8` | |
| w2-input-picks | `e2d395c6f` | no status change; `DefineTextTest` 13 of 16 lines | none | recompiler change |
| w2-avm2-loaders | `e3150f545` | +2: `from_shumway/avm1movie`, `mixed_avm/avm2_loads_avm1_events`; +1 new row; `avm2_loads_avm1` stays a pass with its corrected golden | none | its render canary was still running; CI grades every picture |
| w2-global-instances | `345a831b3` | +1: `avm1/global_instance_decls`; gnash `argstest-v6` to `-v8` mismatch to rm; +7 new rows | none | |
| w2-3d-layers | `3385d5134` | +2 new rows | the same two; `avm2_turned_paint` and `_text` move by a few bytes | |
| w1-lowq-scenes | `82cd3e5ae` | +2 new rows | +18 (14 `blend_modes`, two `avm2_layer_group_*`, `symbol_class_conflict`, `displayobject_scrollrect`); +2 new | recompiler change |
| coordinator | `2ef4a2be8` and the two before it | +2 new rows (`avm2_localconnection_no_listener`, `_from_complete`) | none | see below |

Expected in all, with the two rows of the table above: graphics trace 5,199 of 5,364, pictures 672 pass.

Coordinator follow-ups:

- **LocalConnection:** Flash refutes "a send from the I/O poll is checked at delivery". No listener at the send is an error, from a `complete` handler too. Only an AVM1 child
  that connects in the tick after `complete` still gets the message. The unstable Linux line was the player's shared memory, which a killed player leaves behind: run such captures under `unshare -Ur --ipc`.
- **`avm1/get_variable_in_scope`:** Flash 32 prints the primitive warning twice, the golden (an older recording) not at all, ours once. `SetVariable`'s own target counts now, so ours equals Flash.
  The golden needs a ruling, like `getvariable-v6` to `-v8`.
- **Hairlines at LOW:** `lqs_points_down` (strokes under 1 px round down) is gone. The merged w1-lowq-scenes branch still had it, so `symbol_class_conflict` failed here with 449 channels; Flash rounds the point to nearest. 25 stroke rows checked, none moved.
- **Runs:** graphics 51704416806, no-graphics 51704419591, at `2ef4a2be8`.
- **Mouse replay works** (`--type-after` a line that appears once the window is there): `loadMovieTest` and `ButtonEventsTest` differ from their goldens only in trailing blanks (Linux only: the replay does not run on Windows, so a ruling is needed).

**Interim 4 result (graphics; merged into master).** Row list: `interim-4-graphics.json`.

| axis | interim 3 | interim 4 | lost |
|---|---|---|---|
| trace, graphics | 5,173 of 5,345 (93 rm, 79 mismatch) | **5,199** of 5,364 (89 rm, 76 mismatch) | none |
| pictures | 649 pass, 106 fail | **672** pass, 88 fail (18 gains, 5 new rows) | none |

Both equal the prediction. Five failing text pictures moved well away from their goldens (`text/auto_size/{width,height,return}`, `fonts/embed_matching/{match_style,fallback_preferences}`), as
`w1-lowq-scenes-report.md` had announced. The three `auto_size` goldens are Ruffle's, and ours is now 6, 1 and 849 px from the Flash LOW captures: golden candidates, they need a Windows capture. For the two `embed_matching` rows there is no Flash LOW capture.
No-graphics (`interim-4-no-graphics.json`): **5,197** of 5,364 (89 rm, 78 mismatch), was 5,171; no losses. The modes differ only in `audio/aac` and `avm2/audio_computespectrum`, as before.

### Landed after interim 4 started (graded by interim 5)

| Slot | Commit | Expected trace | Expected pictures | Notes |
|---|---|---|---|---|
| w2-filters | `37efbe90c` | no change | no status change | three goldens replaced (`glow_pass_scaling`, `displacement_map_through_filters`, `blur_pass_scaling`) and two regression goldens, all Linux == Windows; ours equals all five exactly. AVM2 rendering changed: `categories=full` |
| coordinator | `fb31d2ccd` | +2 new rows | +2 new (`avm2_layer_group_alpha_high`, `_erase_high`) | painted alpha 0 erases an ALPHA layer's group at HIGH too |
| coordinator | `9f8562f4c` | +2 new rows | +2 new (`avm2_displacement_modes`, `lowq_pen_ties`) | several displacement filters in one frame each get their own map; `draw` of a gradient at HIGH reads one ramp entry: a few pictures with `BitmapData.draw` of a gradient may move by a few levels |
| 23 goldens (RULED) | `7201a51d1` | +4 against interim 4: `get_variable_in_scope`, `GradientFillTest` (fp10), `loadMovieTest`, `ButtonEventsTest`; `global_proto_decls_delete` stays rm (2 warning lines) | +1 `from_shumway/gradient`; `acid-gradient` misses by 3 channels, `acid-gradient-0` by 2; the filter rows count the distance to Flash now | 175 `fixes.json` entries |
| w3-avm1-small | `5af53178a` | +13 new rows | none | string targets, method scope, `XMLNode`, `fileList`, blurs without room |
| w3-pixel-tail | `33967d549` | none | +5: `avm2/bitmapdata_opaque`, `avm2/blend_scroll`, `visual/simple_shapes/text_field_mask`, gnash `place_object_test`, `from_shumway/gradientTransform` | |
| w3-lowq-residues | `f6640a96d` | +2 new rows | +2 new, + `visual/fonts/glyph`; many failing text rows move toward Flash | |
| w3-avm2-media | `7377bf3f3` | +4 new rows; `from_shumway/esc` 0 to 1 line | none | second version; the first was refuted by captures |
| w4-turned-objects | `15206ab56` | +4 new rows | +4 new, on budgets | |
| w4-filter-rows | `db0d40d2e` | none | none; `visual/filters/bevel` 7,075 to 6,274 | |
| w3-avm1-children | `003ff26fd` | +5 new rows | none | |
| coordinator | `4e654a374` | -1: `regression/avm2_timeline_gradients` (see below) | see below | merge fix and fixture goldens |
| 13 goldens (7 RULED) | `c7f739174` | +1 `from_shumway/flash_text_TextField`; `file_reference_list_browse_{select,cancel}` stay passes; `avm2/sprite_dropTarget` stays rm | pass: `text/auto_size/{width,height,return}`, `acid-bitmap-draw_quality_low`, `scroll_rect_mask`, `avm2_button_scroll_rect`; still fail: `acid-text-6`, `-x`, `-escape` | 188 `fixes.json` entries |

**Interim 5** runs at `c7f739174`: graphics 51723905727 (`full`, pictures), no-graphics 51723920972 (`full`). Expected trace, graphics: 32 new rows, all pass; +4 (goldens above), +1, -1: **5,235 of 5,396**.
Pictures: grade by name; the rows above are the prediction.

- **A bug that only the merge had:** w3-lowq-residues added a fifth field to `LowqSpan`, w3-pixel-tail read the same spans as four integers. `blend_scroll` and `bitmapdata_opaque` failed and `acid-bitmap-draw_quality_low` timed out. Fixed, with an assertion on the size.
- **Turned `scrollRect` at LOW:** the finer rounding grid of w4-filter-rows moved children by a pixel in 2 of 32 cells, away from Flash. Whole twips again when the parent is off the twip grid (`tag.c`, `lowq_tsnap_delta`).
- **`avm2_timeline_gradients` and `_stroke_gradient`:** the goldens were our own old output. Since `9f8562f4c` ours equals Flash in three of the four values that were wrong. Left: `getPixel` of a reflected linear ramp exactly at its end, `5f00` where Flash has `6000`. An honest miss, not a regression.
- **Checked locally after the merge:** 44 trace rows, 72 pictures, then 32 rows again after the last fixes. The failing pictures have the numbers of the slots' reports.
- **`BitmapData.draw` of a translucent gradient** is still up to 3 levels off (`draw_grad`): no fixture made.
- **Watch `avm2/away3d_advanced_shallow_water_demo`:** w2-filters makes it slower, about 18 s expected on CI against the 30 s limit. A timeout there would be a trace loss. Locally it passes, 17.7 s.
- **Checked locally after the merge:** 41 filter, blend, cached-bitmap, text and turned-object rows for w2-filters, then 18 layer and blend rows for the HIGH rule (`$R/ptimg.sh`). The rows that fail are failures the w2-filters
  report lists, plus `avm2/blend_scroll`, which has the same 391 channels as in interim 3 and the same picture without the HIGH rule.
- **The two `_high` rows pass on a budget** of 4,226 and 3,828 channels, which is what we differ by today, at edges. Without the rule the alpha row has 6,334; the erase row does not change.

**Interim 5 result (both runs done, merged into master).** Row lists: `interim-5-graphics.json`, `interim-5-no-graphics.json`.

| axis | interim 4 | interim 5 | lost |
|---|---|---|---|
| trace, graphics | 5,199 of 5,364 (89 rm, 76 mismatch) | **5,233** of 5,396 (86 rm, 77 mismatch) | 3 |
| trace, no-graphics | 5,197 of 5,364 (89, 78) | **5,232** of 5,396 (86, 78) | the first 2 |
| pictures | 672 pass, 88 fail | **707** pass, 75 fail (13 gains; 10 new rows, all pass) | none |

Expected 5,235. The five gains and 32 new rows are as predicted. The losses:
- `regression/avm2_timeline_gradients`: predicted.
- `regression/avm2_graphics_runtime`: not predicted. Its golden line `grad_mid=7c8300` was our own old value. Flash 32 says `807f00` (Linux and Windows), ours said `7f8000`: a linear ramp read exactly between two entries.
  `BitmapData.draw` now uses the GPU's tie rule (`grad_tie` in `render_webgpu.c`, `grad_tie_low` in `avm2_cpu_raster.c`) and gives Flash's value; the golden is Flash's.
- `from_shumway/as3-loader/bug1157243/empty`, graphics only: the known load-sensitive row (`.claude/pipeline-handoff.md`); it passes locally.

### Landed after interim 5 started (graded by the final run)

| Slot | Commit | Expected trace | Expected pictures | Notes |
|---|---|---|---|---|
| w3-speed | `6815e5e9d` | none | none | 167 rows compared with clean master, 0 differences; the index checks itself with `-DSWF_CLIP_INDEX_VERIFY` |
| w4-high-raster + coordinator | `ed3b45eab` | +1 new row (`avm2_gradient_ties`); +3: `avm2_graphics_runtime` and `avm2_timeline_gradients` back to pass, and `bug1157243/empty` if it is lucky | +4: `avm2/graphics_draw_triangles`, `visual/drawing_api/lines_in_open_fill`, `acid-scale`, `visual/cache_as_bitmap/avm1_color`; -1: `acid-blend-2` `output.10` (one channel, 131 off against 130). `acid-mask`, `avm2_button`, `strokes/scale` closer, still fail | about 123 HIGH pictures move |

| w2-filters, second delivery | `d69e2afb5` | none | +2: `from_shumway/acid/acid-filter`, `visual/filters/displacement_map`; `avm2_turned_vary_low` 154 to 158 (budget 158) | the slot delivered it at 03:17 UTC, after its first delivery had landed; nobody noticed until the prune check |
| browser links | `ee96c43f1` | none | none | the Pages build did not link (`uncompress`); found by the first deploy of the closeout |

**FINAL runs:** graphics 51735087421 (`full`, pictures), no-graphics 51735102746 (`full`), at `d69e2afb5`. (51733873693 and 51733884668 at `ed3b45eab` were cancelled: they did not have the second w2-filters delivery.)
**Expected:** graphics trace **5,237 of 5,397** (5,236 without `empty`); no-graphics 5,235; pictures **712 pass, 70 fail**.

**FINAL result (both merged into master).** Row lists: `final-graphics.json`, `final-no-graphics.json`.

| axis | interim 5 | final | lost |
|---|---|---|---|
| trace, graphics | 5,233 of 5,396 | **5,237** of 5,397 (86 rm, 74 mismatch) | none |
| trace, no-graphics | 5,232 of 5,396 | **5,235** of 5,397 (86, 76) | none |
| pictures | 707 pass, 75 fail | **711** pass, 71 fail | `acid-blend-2` `output.10` (priced); `regression/avm2_turned_vary_low` (its first budget missed by one channel, 511 against 510; raised after the run) |


- **A bug that only the merge had:** master crops filter passes to what `render_webgpu_draw_shape` noted; the HIGH scan returned before that. Both sides call `filter_ext_note_draw` now.
- **Lead 1 of the w4 report is done** (cached objects cut their alpha as in a layer): `avm1_color` and `bitmapdata_draw_cab_quality` are exact.
- **Gradient ties:** 19 bits, start to the nearest, step cut (1,612 of 1,612 in the FP32 probe). Open: turned boxes, where AVM1's 18-bit rule is the one that passes `GradientFillTest`.

### Open

- **Oracle requests still open:** none of the wave 2 ones, except item 3 of `w2-3d-layers-report.md`, which is with w3-lowq-residues. The others are in `wave-1-captures/wave-4-prep/`.

## Flash captures

**Done 2026-12-24, results in `wave-1-captures/README.md`:** 1, 2, 3, 5, 6, 7, 8, 10, 11, 12, 16 (traces only), 21, 22. **Not done:** 4, 13, 14, 15, 16 (picture), 17, 18, 19, 20, and
the requests at the end of the w1-avm1-captured-rules, w1-lowq-curves and w1-3d-objects reports. 9 needs mouse clicks.

1. w1-device-text 1: `device_metrics`, Linux and Windows (compile `Test.as` first; install the two fonts of its `test.toml`).
2. w1-device-text 2: gnash `TextFieldTest`, Linux, with the test's `fonts.conf`.
3. w1-device-text 3: `visual/fonts/device-font`, Linux, LOW, direct, both Tinos files.
4. w1-device-text 4: `edittext_device_transform_negative`, Windows, `TestFont.ttf` installed.
5. w1-global-builders 1: seven fixtures in `w1-global-builders-fixtures/` (generate with `mk_differential.py` and `mk_identity.py`), Linux; compare with each `ours.txt`.
6. w1-global-builders 2: `avm1/global_proto_decls_delete`, Linux, without `--log-warnings`: possible replacement golden.
7. w1-gnash-core 1: `two_loads_swf{6,7,8}.swf`, Linux, 3 s each: which of two overlapping loads survives, and whether `LoadVars` follows.
8. w1-gnash-core 2: `ns_seek.swf`, Linux, 15 s, `square.flv` beside it.
9. w1-gnash-core 3: `loadMovieTest` needs mouse clicks, which the oracle cannot send: stays open.
10. `flash_net_SharedObject`, Windows: Linux FP32 prints 50 where the golden says 24. If Windows agrees, golden fix (+1).
11. w1-avm2-loaders: `mixed_avm/avm2_loads_avm1`, `_v9`, `_v10`, 10 frames, Linux. These decide step 2.
12. w1-avm2-loaders: the eight `fps/` probes, 10 frames, and `order` (compile first), 30 frames.
13. w1-platform-rows 2: an uncaught error in a `Timer` listener and in a `setInterval` callback.
14. w1-lowq-caps 1: round joins with turns of 50 to 80 degrees, and 90 between 45-degree legs, widths 6 to 24, LOW, Linux (probe still to be written).
15. w1-lowq-caps 2: `low_caps/Test.as` with square caps and mitre joins, plus one turn per cell, LOW, Linux.
16. w1-gnash-textfield 1 and 2: `create_probe.py` writes `probe_v{6,7,8}.swf`; traces of all three, 10 frames, and a `--screen` image of `probe_v8.swf`.
17. w1-bitmap-edges 1: `regression/avm2_bitmap_keep`, frame 8, HIGH, image and trace, Linux.
18. w1-bitmap-edges 2: `regression/avm1_bitmap_keep`, the same.
19. w1-bitmap-edges 3: turned, shrunk, smoothed bitmaps at 5, 15, 60, 120, 240 and 300 degrees, HIGH and LOW (change the angle list, build with mxmlc).
20. w1-bitmap-edges 4: `avm1_attach_bitmap_high` with a transparent `BitmapData` (build with mtasc).
21. w1-avm1-target-paths 1: `path_probe_swf6` (build with `make_probes.py`), 1 frame, Linux.
22. w1-avm1-target-paths 2: `scale_probe_swf4`, 1 frame, `--log-warnings`, Linux.
- Real-GPU timing of kept mip levels: the page of `mip-cost-probe`, once the machine is free (box lock).

## Leads for wave 2

- `TextFormat-v7/-v8`: embedded imported font, name lookup misses in `textFormatGetTextExtent` (cause and numbers in the w1-device-text report). Fix the `NO_GO_REGISTER.md` line that calls it device-font metrics.
- Right-aligned EMBEDDED text stops one twip short (`edittext_device_transform_layout`, 8 lines): price all right-aligned embedded rows.
- `flash_text_TextField2`: our embedded `Times Roman` field wraps after two letters.
- `global_instance_decls`: eleven one-constructor rules, about 40 lines of code, would make it a pass (w1-global-builders report, section 4).
- In a child movie of the other version group: a text field is not an instance of the child's `TextField`, and `NetStream.time` is undefined.
- The first `new Color` overwrites a script's own `Color.prototype.getRGB`.
- `avm2_date.c:249` samples summer time only correctly in February: AVM2 dates are an hour off for part of the year in the browser. Three-line fix, `categories=full`.
- `NetStream.close()` is a stub, and `seek()` during playback does not move `time`.
- (RULED 2026-12-24: yes, low priority; now in w2-avm1-media) gnash `Stage-v6/-v7/-v8`: the bare golden records window-manager resizes and cannot pass by a rule. Swapping it for the FP32 Linux capture plus a screen-size setting would give 3 rows. Decide together with the Windows-recorded rows (w1-platform-rows).
- An unloaded AVM1 child under an AVM2 parent keeps running for ever (`loader_drop_content`).
- `asnative_instrument`: about 30 player-global wrappers would have to look `ASnative` up when called (M).
- `acid-stroke-0`: 137 of its 148 wrong pixels are one thin rotated rectangle whose corners land 1 px off (path points of a thin pen at LOW).
- Painted wrap of a word broken by characters (`tf_ww_wrap_line` in `tag.c`, `avm2_text.c` 3835) still puts the trailing space on its own line.
- A field whose only word is broken by characters counts one line too many (AVM1, SWF 8).
- Device-text rows filed as untestable can be checked by swapping the test's font for Liberation Serif and comparing with the FP32 capture.
- Keep the texture of every AVM2 `Bitmap`, not only shrunk ones (about 0.9 ms per 512 x 512 draw). Measure a blitting game first.
- AVM1 `applyFilter` with `BlurFilter(0, 0)`; `loadBitmap` of a lossless image without alpha probably should answer `transparent == false`. Both need captures.
- `actionSetProperty` resolves its target with older helpers than `getProperty`: `a/child` and `a:child` probably do not reach a clip (not measured).
- FP32 prints the debug line for primitives on `eval` paths too; four passing rows (`getvariable-v6..8`, `path_format_test`) have goldens without it. Golden fixes plus one call, no status gain.
- `LoadVars` at SWF 8: only the last of two overlapping loads arrives, as for `XML` (capture 7). w1-gnash-core does it for `XML`; check whether it does it for `LoadVars`.
- w1-avm2-loaders step 2 with a LocalConnection rule that keeps `_v9` and `_v10` (goldens = Windows Flash). `avm2_loads_avm1`: the golden's order is not Flash's; a full Flash golden needs a click.
