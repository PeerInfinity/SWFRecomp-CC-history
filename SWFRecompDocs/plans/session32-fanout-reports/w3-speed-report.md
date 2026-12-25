# w3-speed: faster mouse moves, faster test builds

**Status: final.** Complete, gated, and the render canary has finished.

**New file:** `SWFModernRuntime/include/libswf/movie_values.h` (a header, found through the existing `-I`; no source list changes).
Changed: `action.h`, `swf.h`, `action.c`, `date.c`, `avm2_display.c`, `avm2_globals.c`, `swf.c`, `swf_core.c`, `tag.c`, `tag_stubs.c`, `ruffle-tests/verify_output.py`. No recompiler change.

## Verdicts

1. **Mouse move: GO.** The cost now grows with the number of clips, not with its square. At 1,600 clips a move takes 38 million instructions instead of 3.06 thousand million (80 times fewer).
   The clips are found through an index that is built for one mouse event and then dropped. That is not the "give each entry its clip" of the brief; the reason is below.
2. **Test builds: GO.** Each per-test define goes only to the files that name it. A second row of the same kind takes 1 to 4 s; on master 11 of the 20 measured rows took over 30 s, with the patch 4, and ccache's direct mode hits (0 % of hits before, 98 % after). No changed define is missed.
3. **CI cache key: it still fits, and is safe.** Two optional changes are described below; I did not edit the workflow.
4. **Gate: passed.** 151 rows in both modes: every trace and all 175 pictures are equal by md5 to clean master.

## 1. Mouse moves

Instructions for one mouse move (callgrind, no-graphics, `-O2`). The movie has N clips, each with 4 nested one-shape sprites. "Plain" has no handlers; "handlers" has an `onPress` on every clip.

| clips | plain, before | plain, after | handlers, before | handlers, after |
|---|---|---|---|---|
| 100 | 13,894,064 | 2,107,960 | 14,601,555 | 2,728,187 |
| 400 | 221,641,741 | 8,928,190 | 226,042,591 | 11,298,118 |
| 1,600 | 3,057,027,245 | 38,050,647 | 3,071,907,248 | 37,794,635 |

"Before" is `2ef4a2be`, "after" the merged tree; the merge did not touch these paths. The 100 and 400 rows are the average of 20 moves. The 1,600 rows are (run with 4 moves - run with 2 moves) / 2, because 20 moves under callgrind take too long on master.

**How it works.** `clipIndexBegin` / `clipIndexEnd` (`action.c`, below `child_mc_cache`) bracket a mouse walk. The first lookup inside builds three chains over the clip table (by name and parent, by display entry, by parent) and one per display list.
`findOrCreateMovieClip`, `resolveMCDisplayEntry`, `resolveMCDisplayList`, `pickEntryClip`, `pickScriptChildren`, the pixel-bounds loops, `ng_findDisplayEntryByName` and `ng_overlay_entry_as_transform` use it. A script call or a button state change inside a walk is bracketed by `clipIndexSuspend` / `clipIndexResume`, so it runs with the old scans and the index is rebuilt after it.

**Why not a clip pointer kept in every entry.** Names, depths, parents and list slots are written in many separate places, and the lists move when they grow (`ng_spriteDLRealloc`, `ng_freeSpriteDL`; the two open memory gates in `PROJECT_STATE.md`). One missed write would give a wrong clip or a dangling pointer.
The index holds nothing across a script, a placement or a removal, so there is nothing to keep right there. Every candidate is still tested with the full condition of the scan it replaces, in the same order. Names with non-ASCII bytes go to the old scans.

**Checks.** `-DSWF_CLIP_INDEX_VERIFY` runs the index and the old scan side by side and aborts when they differ. With that define **and** AddressSanitizer I ran 94 rows in both modes: every AVM1 row with mouse input, plus the `swapDepths`, unload, `loadMovie` and hit-area rows. There was no abort and no sanitizer report, and all traces and 53 pictures equal the normal build. Leak checking was off.
Three benchmark movies (100 and 400 clips) pass the same way.

**Still quadratic, not touched:** see the leads.

## 2. Test builds

**What changed**

- `verify_output.py`: the class `DefineScanner` reads each source and every header it includes (in all `#if` arms, found the way gcc finds them), drops comments, and passes a per-test define only when its name is there. When it cannot follow an include it passes them all. Defines from `SWFRECOMP_EXTRA_DEFINES` and those fixed for a mode still go to every file.
- `movie_values.h` is included at the end of `swf.c` and `swf_core.c`. It holds `root_movieclip` (its initial value needs the frame count) and small functions for the stage size, window size, scale factor, file sizes, data-file flag and sandbox flag. `action.c` and `date.c` no longer include `constants.h`.
- What still makes a second copy of `action.c`: AVM2 or not, quality LOW or not, and the rare `LOG_FETCH`, `ALLOW_NETWORKING`, AIR, `MOCK_PLATFORM` and mock-screen rows. On this corpus that is four common copies per mode.

**20 mixed rows, each run from an empty cache, all four runs at the same time on 4 cores**

| | no-graphics, before | after | graphics, before | after |
|---|---|---|---|---|
| wall time | 467 s | 237 s | 526 s | 294 s |
| ccache calls | 1,320 | 1,320 | 1,440 | 1,440 |
| hits, direct | 0 | 943 | 0 | 1,036 |
| hits, preprocessed | 947 | 13 | 1,053 | 26 |
| misses | 373 | 364 | 387 | 378 |

Measured on the merged tree against clean `5ca59214`. The miss counts are almost equal because each row's own generated files always miss; what changed is that the large runtime files are no longer among them.
The first rows are dominated by the one compile of each copy (four rows of 36 to 95 s). The other 131 gate rows, on a warm cache:

| 131 rows | no-graphics, before | after | graphics, before | after |
|---|---|---|---|---|
| median row | 4.0 s | 2.3 s | 6.3 s | 3.6 s |
| sum | 1,526 s | 508 s | 1,817 s | 612 s |
| rows over 20 s | 27 | 3 | 26 | 3 |

The box was running other checks during these, so read them as a trend. The 20 rows above, repeated with a warm cache before the merge: 36 s and 81 s in all.

**Per row (seconds), and md5 of trace and pictures against clean master**

| row | no-graphics, before | after | graphics, before | after | md5 |
|---|---|---|---|---|---|
| `avm2/mouse_empty_parent` | 81.3 | 83.7 | 91.9 | 94.9 | equal |
| `avm2/stage3d_program_constants_bytearray_le` | 46.0 | 6.1 | 52.3 | 12.0 | equal |
| `from_shumway/acid/acid-text-6` | 38.8 | 39.2 | 46.2 | 47.9 | equal |
| `from_gnash/actionscript.all/Sound-v8` | 36.0 | 36.3 | 39.3 | 38.1 | equal |
| `avm1/place_and_lookup` | 30.8 | 2.1 | 32.8 | 2.8 | equal |
| `from_shumway/acid/acid-textfield` | 42.5 | 39.5 | 44.1 | 44.3 | equal |
| `regression/avm1_edittext_restrict_onchanged` | 1.7 | 1.4 | 3.6 | 2.9 | equal |
| `avm1/edittext_asfunction_case_insensitive` | 1.7 | 1.4 | 3.5 | 2.8 | equal |
| `avm2/array_unshift` | 3.0 | 1.6 | 4.8 | 3.4 | equal |
| `from_avmplus/as3/Types/Conversions/ImplicitConversionsFalse` | 3.6 | 2.1 | 5.4 | 3.9 | equal |
| `avm1/rotation_table` | 2.1 | 1.6 | 3.9 | 3.2 | equal |
| `avm1/stage_scale_mode` | 30.6 | 1.2 | 33.2 | 2.9 | equal |
| `avm2/textfield_input_dead_keys_windows` | 3.1 | 1.7 | 5.0 | 3.5 | equal |
| `visual/mask_far_translation` | 3.0 | 1.8 | 5.4 | 3.6 | equal |
| `from_gnash/misc-swfc.all/button_test1` | 31.9 | 1.9 | 34.6 | 3.9 | equal |
| `avm1/mcl_target_jpg` | 31.2 | 1.7 | 35.7 | 3.9 | equal |
| `avm2/tab_ordering_stage_tab_children` | 3.2 | 1.8 | 5.4 | 3.4 | equal |
| `avm1/focus_keyboard_press` | 2.4 | 2.1 | 4.4 | 3.6 | equal |
| `regression/avm1_timer_root_goto_stopped_nf` | 34.0 | 1.4 | 34.4 | 2.8 | equal |
| `from_gnash/misc-ming.all/EmbeddedFontTest` | 39.7 | 7.9 | 39.6 | 9.7 | equal |

**No define is missed.** Two proofs:

- *Preprocessor.* For each `.c` file of an AVM2 row and an AVM1 row, in both modes, I set each of the 28 defines to another value and removed it, and compared `gcc -E` with all defines against `gcc -E` with only those the scanner passes. 0 differences.
- *Objects.* I built one AVM2 row (`avm2/bytearray`, at `-O0` for speed) through `compile_native` with a warm cache, changed each define in turn, and compared all objects with the first build. Unchanged defines gave equal objects. The changed objects, graphics mode. In no-graphics `swf_core.o` takes the place of `swf.o`; `SWF_GPU_MAX_TEXTURE_ARRAY_LAYERS` and `HEADLESS_RENDER_ENABLED` change nothing; and `main.o` (window size), `avm2_net.o` (audio), `tag.o` and `render_webgpu.o` (quality) drop out:

| define | objects that changed |
|---|---|
| `MOCK_DATE_TIME` | avm2_date.o avm2_number.o date.o math.o |
| `MOCK_PLATFORM` | action.o avm2_globals.o |
| `LOG_FETCH` | action.o avm1_amf.o avm2_display.o avm2_globals.o avm2_media.o avm2_net.o utils.o |
| `SWF_RUNTIME_AIR` | action.o avm2_globals.o avm2_net.o |
| `SWF_PLAYER_MODE_RELEASE` | avm2_error.o |
| `SWF_HARNESS_WITH_AUDIO` | avm2_media.o avm2_net.o |
| `SWF_GPU_MAX_TEXTURE_ARRAY_LAYERS` | render_webgpu.o |
| `SWF_AVM2` | action.o avm2_cpu_raster.o main.o |
| `VIEWPORT_WIDTH` | main.o swf.o |
| `VIEWPORT_HEIGHT` | main.o swf.o |
| `VIEWPORT_SCALE_FACTOR` | swf.o |
| `HAS_CHILD_MOVIES` | swf.o |
| `HAS_DATA_FILES` | swf.o |
| `HAS_TEST_HARNESS` | main.o |
| `MAX_EXECUTION_MS` | swf.o |
| `SWF_FILE_SIZE` | swf.o |
| `SWF_BYTES_LOADED` | swf.o |
| `SWF_ONDISK_SIZE` | swf.o |
| `SWF_URL` | avm2_amf.o avm2_bytearray.o avm2_display.o avm2_error.o avm2_globals.o swf.o |
| `MAX_FRAMES` | avm2_main.o swf.o |
| `HEADLESS_RENDER_ENABLED` | capture.o tag.o |
| `MSAA_SAMPLES` | action.o avm2_display.o draws.o render_webgpu.o tag.o |
| `ALLOW_NETWORKING` | action.o avm2_error.o |
| `PLAYER_VERSION` | - |
| `SWF_SANDBOX_LOCAL_WITH_FILE` | swf.o |
| `MOCK_SCREEN_WIDTH` | action.o |
| `MOCK_SCREEN_HEIGHT` | action.o |
| `AVM2_ATOM_BITS` | avm2_array.o |

Nothing in the runtime reads `PLAYER_VERSION` yet, so it changes nothing, as on master.

## 3. The cache key of `ruffle-tests.yml`

**It still fits.** The key only decides which old cache a job starts from. ccache checks the flags and the content of every file, so an old cache can cost time but cannot give a wrong object. The `300M` limit is enough: 151 rows of one mode left 40 MB or less, against up to 68 MB before.

Two optional changes:

1. **Save only when the runtime changed.** Every run now saves a new entry (`run_id`), even when no runtime file changed. Use
   `ccache-ruffle-shard-${{ inputs.mode }}-${{ hashFiles('SWFModernRuntime/**', 'ruffle-tests/verify_output.py') }}`
   and keep the two `restore-keys`. The prune step strips a trailing `-<number>` to group entries, so its `sub(...)` has to strip a hash too, or it will never prune these.
2. **Let the saved cache hold all copies.** The first shard to finish saves for all. A copy of `action.c` that its rows did not need (LOW, or AVM2) is then compiled by every shard that needs it, about 50 s each, in every run until a saving shard happens to have it. This is the larger gain. In `setup-parallel`, build one row for each of the four copies (`avm1/color`, `avm1/array_concat`, `avm2/array_concat`, and an AVM2 row with `quality = "low"`) before the shards start, save the cache there, and make the shards restore-only.
   With change 1 as well, that step does nothing when the runtime did not change.

I have not measured either on CI.

## Gate and regression results

- Gate: 151 rows from all 15 suites, chosen at random, with up to half of the larger suites' picks from rows with input. no-graphics 151 of 151 equal, graphics 151 of 151 equal, 175 pictures equal. 32 rows print nothing; for those the pass or fail status was compared.
- 28 of the 151 are `regression/` rows, all equal to master in both modes.
- With the 94 mouse, `swapDepths` and unload rows of item 1 added, 34 `regression/` rows ran on both trees in both modes: all equal.
- Those 94 rows on clean master against the patch (normal build): 94 of 94 equal in each mode, 53 pictures equal.
- Render canary: all 264 rows that `render_canary_tests.txt` had before the merge, in graphics mode, every trace and all 517 pictures equal by md5 to clean master. I ran the rows with my own loop over `verify_output.py`, not with `render_canary.py`, so that they shared the gate's caches.
- **After the merge.** The gate, the canary, the 94 mouse rows and the full object test ran on `2ef4a2be` against the patch. Master then moved to `5ca59214` (the filter patch), and I merged it, without conflicts. On the merged tree against clean `5ca59214`: the 20 headline rows, 58 filter, mouse, `swapDepths` and unload rows, both modes, all equal by md5 (66 pictures). 23 of the mouse, `swapDepths`, unload and hit-area rows ran again there with AddressSanitizer and the self-check: clean. The preprocessor proof (AVM2 row) and the "after" instruction counts were repeated on the merged tree too.

## EXPECTED-FLIP LEDGER

**None, on either axis.** No trace row and no picture should change, in graphics or no-graphics. Any flip on CI is a bug in this patch.

Grade with `categories=full` and in both modes: `swf_core.c`, `tag_stubs.c`, `avm2_display.c` and `avm2_globals.c` changed. The first run compiles the whole runtime again, because every file's key changed.

## Not finished

- The browser build was not compiled here (no Emscripten on this box). `gcc -fsyntax-only` of the changed files with the browser's defines gives only the two missing declarations that master has too. The WASM link-smoke job of `ruffle-tests.yml` covers it.
- `compile_wasm` in `verify_output.py` still passes every define to every file; it is one `emcc` call without ccache, so there was nothing to gain.

## New unclaimed leads

1. **The frame loop is still quadratic in the clip count.** `advance_nested_sprite_frames_impl` and `ng_mc_for_sprite_obj` call `actionFindMovieClipByName` for each sprite in each frame, and placement calls the scanning `findOrCreateMovieClip`. After this patch that is most of the time of a large movie. Scripts run there, so it needs more `Suspend` points than the mouse walks.
2. `s_hit_area_tbl` is searched once per clip when many clips have a `hitArea`.
3. `MSAA_SAMPLES` still doubles `action.c`, `avm2_display.c` and `tag.c`. A run-time value for it would halve the common copies.
4. `compile_native` compiles one file at a time. Compiling two or three at once would shorten the first row of every shard.

## LOCAL ORACLE REQUESTS

None.

## The gate rows

- `regression/array_element_type1_args`, `regression/avm1_applyfilter_convolution`, `regression/avm1_attached_clip_button_click`, `regression/avm1_button_pick_order`, `regression/avm1_child_timeline_frame1_stop`, `regression/avm1_cxform_override_overflow`, `regression/avm1_drag_pick_up_again`, `regression/avm1_edittext_cut_copy_selection`, `regression/avm1_edittext_html_delete_runs`, `regression/avm1_edittext_html_typed_runs`, `regression/avm1_edittext_maxchars_clips_insertion`, `regression/avm1_edittext_restrict_onchanged`, `regression/avm1_mc_button_unified_pick`, `regression/avm1_set_new_text_format_paragraph`, `regression/avm1_textfield_delete_native_v8`, `regression/avm1_timer_root_goto_stopped_nf`, `regression/avm1_version_gating_presence_swf10`, `regression/avm2_bitmapdata_draw_textfield`, `regression/avm2_group_alpha_multiply`, `regression/avm2_group_alpha_shadow_shape_a50`, `regression/avm2_morph`, `regression/avm2_simplebutton_click`, `regression/avm2_stroke_curve_scale_s16_w4_k0`, `regression/avm2_textfield_script_edits`, `regression/avm2_turned_container`, `regression/group_alpha_multiply`, `regression/lowq_curve_probe`, `regression/lowq_glyph_probe_df2`
- `avm1/bitmapdata_applyfilter_colormatrix`, `avm1/button_goto`, `avm1/button_key_events`, `avm1/button_keypress_vs_textinput`, `avm1/capabilities_resolution`, `avm1/click_block`, `avm1/displacement_map_filter_disposed_map`, `avm1/do_init_action_child`, `avm1/edittext_asfunction_case_insensitive`, `avm1/edittext_restrict_paste`, `avm1/file_reference_download_cancel_request`, `avm1/focus_keyboard_press`, `avm1/focusrect_focuslost`, `avm1/focusrect_mouse_swf9`, `avm1/focusrect_swf5`, `avm1/focusrect_swf6`, `avm1/global_swf6_7_8`, `avm1/hitarea_remove_sibling`, `avm1/key_isToggled`, `avm1/mcl_target_jpg`, `avm1/mcl_target_png`, `avm1/netstream_play_flv_screen`, `avm1/place_and_lookup`, `avm1/rotation_table`, `avm1/set_interval`, `avm1/stage_scale_mode`, `avm1/tab_ordering_automatic_order_same_position`, `avm1/tab_ordering_movieclip_enabled_default`, `avm1/unload`, `avm1/unload_nested_child`
- `avm2/array_unshift`, `avm2/bitmapdata_applyfilter_identity`, `avm2/bitmapdata_draw`, `avm2/bitmapdata_draw_cab_quality`, `avm2/bitmapdata_drawwithquality`, `avm2/bitmapdata_encode_png_visual`, `avm2/click_invisible`, `avm2/core_exceptions`, `avm2/edittext_ime_focus_lost`, `avm2/edittext_mouse_selection`, `avm2/flash_media_video_rotation_probe`, `avm2/focusrect`, `avm2/focusrect_focuslost`, `avm2/ime_linux_dead_keys`, `avm2/loader_noninteractive_try_click_root`, `avm2/loader_try_click_root`, `avm2/mouse_empty_parent`, `avm2/mouse_pick_scroll_rect`, `avm2/mouse_pick_text`, `avm2/sprite_with_frames`, `avm2/stage3d_program_constants_bytearray_le`, `avm2/stage3d_texture_bytearray`, `avm2/stage3d_triangle_index_upload`, `avm2/tab_ordering_stage_tab_children`, `avm2/textbox_click`, `avm2/textfield_event`, `avm2/textfield_input_dead_keys_windows`, `avm2/xmldocument`
- `from_avmplus/as3/Definitions/Classes/Ext/DynExtDefaultClass`, `from_avmplus/as3/Definitions/Classes/Ext/PubExtDefaultClassStat`, `from_avmplus/as3/RuntimeErrors/Error1083XmlPrefixNotFound`, `from_avmplus/as3/Types/Conversions/ImplicitConversionsFalse`, `from_avmplus/e4x/XML/e13_4_4_18`, `from_avmplus/ecma3/Date/e15_9_3_8_3`, `from_avmplus/ecma3/Number/e15_7_3`, `from_avmplus/ecma3/ObjectObjects/toLocaleString_rt`
- `from_gnash/actionscript.all/Selection-v8`, `from_gnash/actionscript.all/Sound-v8`, `from_gnash/misc-ming.all/ButtonEventsTest`, `from_gnash/misc-ming.all/ButtonPropertiesTest`, `from_gnash/misc-ming.all/DefineEditTextVariableNameTest`, `from_gnash/misc-ming.all/DefineTextTest`, `from_gnash/misc-ming.all/DragDropTest`, `from_gnash/misc-ming.all/EmbeddedFontTest`, `from_gnash/misc-ming.all/NetStream-SquareTest`, `from_gnash/misc-ming.all/RollOverOutTest`, `from_gnash/misc-ming.all/key_event_test`, `from_gnash/misc-ming.all/loading/loadMovieTest`, `from_gnash/misc-ming.all/place_object_test`, `from_gnash/misc-ming.all/shape_test`, `from_gnash/misc-swfc.all/button_test1`, `from_gnash/misc-swfc.all/hello`, `from_gnash/misc-swfmill.all/background`, `from_gnash/misc-swfmill.all/missing_bitmap`
- `from_shumway/acid/acid-scale`, `from_shumway/acid/acid-text-6`, `from_shumway/acid/acid-textfield`, `from_shumway/avm1/bitmapdata/loadBitmap`, `from_shumway/avm1/hitarea`, `from_shumway/avm1/mouse-transparency`, `from_shumway/avm1/rollover`, `from_shumway/button3`, `from_shumway/fuzz/b480790b84c3a62fe6fa3486d26fd23988a5acd038261c04349ad4368107e6ca`, `from_shumway/mouse/start_drag`
- `visual/blend_modes/shader_without_shader`, `visual/cache_as_bitmap/edittext_hscroll`, `visual/cache_as_bitmap/edittext_scroll`, `visual/drawing_api/gradient_focal_point`, `visual/edittext/edittext_caret_empty`, `visual/edittext/edittext_underline_scale2`, `visual/filters/drop_shadow_scales_with_screen`, `visual/filters/glow_without_composite_source`, `visual/focus_highlight/focus_highlight_avm1_button`, `visual/focus_highlight/focus_highlight_avm2_button_bounds`, `visual/focus_highlight/focus_highlight_basic`, `visual/focus_highlight/focus_highlight_render`, `visual/fonts/font_lookup_as3`, `visual/mask_far_translation`
- `timeline/frame_script_cleanup_replace_then_goto`, `timeline/scene_count_oom`
- `text/auto_size/width`, `text/html_entity_parsing`, `text/html_entity_whitespace`
- `swf/define_shape_style_count/swf1`, `swf/lzma_length_too_long`, `swf/swf_length_zero`
- `import_assets/avm1_non_swf_import`, `import_assets/empty_url`
- `audio/g711_event_mulaw`
- `fonts/embed_name_lookup`
- `mixed_avm/avm2_loads_avm1`
- `stage3d/draw_to_bitmap_data_unconfigured`, `stage3d/scissor_rectangle_invalid`
