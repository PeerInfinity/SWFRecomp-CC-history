# Flash Player 32 captures for wave 1 (2026-12-24)

`*.lnx.txt` / `*.win.txt` are traces from the Linux / Windows projector; `.r1` to `.r4` are repeats; `*.err` files were not kept.
Numbers are those of the capture list in `../INTERIM_1_LEDGER.md`.

| # | file | what it shows |
|---|---|---|
| 1 | `dm.lnx.txt` | Noto Sans and Tinos, 1 to 30 px: ascent and descent round UP in 120 of 120 cases (nearest: 59) |
| 1 | `dmwin.win.txt` | Arial and Times New Roman on Windows: neither rule fits (up 72 of 120, nearest 74). Other fonts than on Linux, so this is not a like-for-like comparison |
| 2 | `mtasc_TextFieldTest.lnx.txt` | field height 17; the golden says 17.05. Run with `run_trace.py --fonts-conf` |
| 3 | `device-font.{low,wrap}.lnx.png` | 3,532 differing pixels to our render before w1-device-text, 3,326 after: closer |
| 5 | `gb_*.lnx.txt` | against `ours.txt` of each fixture: dates differ by time zone only. In a child of the other version group: `t instanceof TextField` is true at SWF 8 root (ours false), `NetStream.time` is 0 (ours undefined), `extTextField` is found (ours undefined), `System.Product` is NOT the root's object (ours is) |
| 6 | `proto_decls_delete.lnx.txt` | equals the golden except that `System.capabilities.manufacturer` comes three lines earlier |
| 7 | `two_loads_swf{6,7,8}.lnx.txt` | SWF 6 and 7: both loads arrive, for `XML` and `LoadVars`. SWF 8: only the last one arrives, for BOTH classes |
| 8 | `ns_seek.lnx.txt` | `seek()` while playing or paused; not analysed |
| 10 | `SharedObject.win.txt` | Windows prints 50 as Linux does; the golden says 24, so the golden is wrong |
| 11 | `avm2_loads_avm1.*` | Linux (4 runs) and Windows (3 runs) agree: `Load complete!` and the four lines around it come BEFORE `hello from avm1!`. The golden has the other order, and a last line that needs a mouse click, which the oracle cannot send |
| 11 | `avm2_loads_avm1_v9.*` | Windows, 3 runs: equals the golden. Linux: two runs print line 8 twice, two not at all |
| 11 | `avm2_loads_avm1_v10.*` | Windows, 3 runs: equals the golden. Linux, 4 runs: never prints line 8 |
| 12 | `fps_*.lnx.txt` | `loader_events_2` and `avm2_loads_avm1_events` at 2, 12, 60 and 120 fps all equal their goldens: the delay is counted in ticks, not in time |
| 12 | `order.lnx.txt` | cut at the time limit; not analysed |
| 16 | `tf_v{6,7,8}.lnx.txt` | not analysed (the `--screen` picture of v8 was not taken) |
| 21, 22 | `path_probe_swf6.lnx.txt`, `scale_probe_swf4.lnx.txt` | not analysed |
| - | `avm1movie.lnx.txt`, `loads_events.lnx.txt` | equal their goldens |

## Taken by s32-coordinator-2 (2026-12-24)

`w1-avm2-small/`: the oracle SWFs of that slot (`w1-avm2-small-oracles/`), Linux unless the name says `win`.

| file | what it shows |
|---|---|
| `blend_transform.win.png` | equals the Linux picture of s27 in every channel, so the golden swap has both platforms |
| `button_{a,b,c,d}*.lnx.txt` | frame scripts of one tick: `a`, `b` (records reversed) and `c` (depths) run Down, Over, Main, Up; `d` (characters exchanged) Over, Up, Main, Down. Record order and depth do not matter. `a` was meant to repeat the corpus golden (Down, Main, Up, Over) and does not: one capture each, so the order may differ between runs |
| `text_l*_r*.lnx.txt` | the printed position of a centred `autoSize` field for seven widths |
| `ConcatIdentity`, `TypedNulls`, `BlendAlpha` | one run each; not compared with ours yet |
| `AtomSort.{lnx,win}.txt` | the platforms differ from 268435456 (2^28) on |
| `WeakKeys{,.r2,.r3}.lnx.txt` | three runs, byte-identical |

`wave-2-prep/`: for the wave 2 briefs. Sources (`Test.as`, `test.swf`) are in the folder of the same name; pictures are FP32 Linux at the quality in the name.

| file | what it is |
|---|---|
| `avm1_bitmap_keep.*`, `avm2_bitmap_keep.*` | picture and trace equal the computed goldens of the two `regression/` rows exactly |
| `turned_layers.{high,low}.lnx.png`, `turned_layers.lnx.txt` | the 18 cells of `w1-3d-objects-oracle/turned_layers`. Trace lines 16, 17 and 20 differ from ours; at HIGH 20,152 px differ by more than 16 levels. `--screen` equals `draw()` |
| `tf_v8.lnx.png` | last frame of the `w1-gnash-textfield` probe at SWF 8 (`--screen` equals `draw()`) |
| `joins2.low`, `square_miter.low`, `thick_curves.low`, `cubics.low`, `thin_bends.low` | LOW strokes and cubic fills; the grid is described in each `Test.as` |
| `turned_smooth_{high,low}` | the cells of `avm2_turned_bitmap` at 5, 15, 60, 120, 240 and 300 degrees |

`lowq_static_text.low.lnx.png` (`draw()`) and `.screen.png`: the probe of `w1-lowq-scenes` (static text and placed AVM1 fields at LOW). The two differ in 10 px.

`wave-2-prep/filters-gradients/`: every `visual/filters/` row and nine other filter and gradient rows at the test's own quality, on Linux and Windows. `RESULTS.txt` compares platforms and goldens. A row marked `size` has a viewport scale in its test, which the capture ignores.

`w2-avm1-media/` (2026-12-24, Linux, answers the requests of `w2-avm1-media-report.md`): `ns_live_seek` (valid live seeks: `Seek.Notify`, then `Seek.Complete` a frame later, then `Buffer.Full`; `close()` sends nothing), `ns_natural_end`, `ns_no_duration`, `netstream_seek_flv` (`onMetaData` comes
before `Buffer.Full`, so the corpus golden's order is not Flash's; no Windows run yet), `stage_fullscreen` (`onResize` in `noScale` only; `fullScreenWidth` is undefined), `blur_zero` (`BlurFilter` 0 or 1 copies the source, returns 0), `load_bitmap` (JPEG is opaque; the two lossless cells failed to load: the probe is wrong),
and the two `date_clock_changes` tables (the skipped spring hour: AVM1 follows ECMA-262, AVM2 uses the standard offset).

`w2-avm1-paths/` (2026-12-24): the five probes of `w2-avm1-paths-report.md` on Linux, and Windows runs of gnash `getvariable-v6` to `-v8`, `path_format_test` (each identical to its s28 Linux capture, the extra debug line included) and `avm1/netstream_seek_flv` (`Seek.Complete` and `Buffer.Full` swap places against Linux: order not fixed, so no golden swap).

`w2-gradients/` (2026-12-24): gnash `GradientFillTest` on Windows, two identical runs. Equal to the Flash 9 golden; differs from the Flash 10 golden only in lines 225 and 230.

## Taken by s32-coordinator-3 (2026-12-24)

`w2-avm2-rules/` (requests of `w2-avm2-rules-report.md`, Linux unless named):

| file | what it shows |
|---|---|
| `timer_*` | a `Timer` listener runs under `_timerDispatch` and `tick`; `timerComplete` under `dispatchEventFunction`, `dispatchEvent`, `tick`. The place of `onFrame` between them changes from run to run. Landed: `regression/avm2_timer_stack_trace` |
| `blend_zero` | our formula also holds at alpha 0 and 1; only OVERLAY with a transparent source was off. Landed: `regression/avm2_blend_transparent_ends` |
| `atom_min.{lnx,win}` | ours equals Linux on all 30 lines, -2^31 included |
| `weak_unread` | equals ours: reading a dictionary does not change the result |
| `weak_kinds` | against ours: a key in a reference cycle stays for all 300 frames (ours drops it), and a `BitmapData` key stays until frame 30, when the allocations start (ours drops it at once). The other 13 kinds agree |
| `script_order_*` (`--no-pin`, 3 runs each) | order of the four frame scripts. `corpus`: Down, Main, Up, Over, equal to the golden (the first 87 lines, then the run goes on). `reversed`: Up, Down, Over with Main FIRST. `one_up`: Over, Main, Up, Down. `swapped`: Up, Main, Down, Over. Runs of one probe agree, so it is a fixed function of the movie, but not of record order or role |

The hand-assembled SWF of `regression/avm2_weak_dictionary_keys` lost its keys in frames 2 and 3 in Flash, not in frame 1 as its golden says; the compiled `WeakKeys.as` gives the golden
(three more runs) and is the fixture now. The other five hand-assembled fixtures of that slot equal their goldens in Flash (the Windows one, `avm2_sort_int_atoms_32bit`, shares its SWF).

`w2-lowq-strokes/lowq_limits.low.lnx.png`: ours differs in 230 px. Rows 0 to 3 (halving limit): 6 px, both in column 5 of row 1 and 3 (bend 10, shifted control). Rows 4 and 5 (halves that turn
by 95 to 110 degrees): columns 0 to 3 and 10, 11 wrong, so the second-halving limit is not a plain angle. Three-arc joins: 14 of 96 cells wrong by 1 to 10 px. Row 14 (cubics): exact, so 12 px holds.

## `after-interim-3/` (2026-12-24)

| file | what it shows |
|---|---|
| `get_variable_in_scope.{lnx,win}` | identical; two warning lines that the golden lacks |
| `avm2_loads_avm1.mouse.lnx` | equals the corrected golden, its mouse click included |
| `loadMovieTest.mouse.lnx`, `ButtonEventsTest.mouse.lnx` | equal their goldens but for trailing blanks (9 and 3 lines) |
| `localconnection.{lnx,win}`, `localconnection_loader.{lnx,win}` | identical on both (`localconnection`: 3 Windows, 2 clean Linux runs; `_loader`: 1 Windows, 2 Linux); every send without a listener gives `error` |
| `avm2_loads_avm1_v{9,10}.lnx` | 3 runs each in a private IPC namespace: all equal the goldens |
| `unload.lnx` | cut after `33 end`; the interval timers of the unloaded children go on |
| `layer_alpha.high.screen`, `layer_erase.high.screen` | the two `visual/blend_modes` rows at HIGH, from the screen |
| `gi_probe_v*.lnx` | native instances, one file for each SWF version |

A killed Linux player leaves its LocalConnection names in shared memory, and the next run finds them "already connected". Run these captures with `unshare -Ur --ipc`, which also makes parallel runs safe.

## `wave-4-prep/` (taken by s32-coordinator-4, 2026-12-24, Flash Player 32 Linux)

Each folder has the source, the SWF, the picture at LOW and HIGH (`{low,high}.lnx.png`) and the log (`*.lnx.txt`, first line is the capture wrapper's).

| folder | what it shows |
|---|---|
| `pen_ties` | static text at LOW with pens exactly on half pixels, in the matrix and in the text record. Ours is exact in every cell, so the 93 px letter of `lowq_static_text` is not a wrong tie rule. Landed: `regression/lowq_pen_ties` |
| `displace` | displacement modes `color` and `ignore`, 24 cells, LOW equals HIGH. Landed: `regression/avm2_displacement_modes`, ours exact |
| `draw_grad` | `BitmapData.draw` of linear, radial and focal gradients, opaque and translucent, 12 cells. LOW equals HIGH, trace and picture. After `9f8562f4c` ours equals the six opaque lines; the translucent ones are 1 level off |
| `turned_more` | requests 1, 2, 4, 5, 6 and 7 of `w2-3d-layers-report.md`, 27 cells; `ours.{low,high}.png` is our picture at `9f8562f4c` |
| `turned_vary` | 42 variants of the cells of `turned_more` that we get wrong, to fit on and to hold out |

## `w3-avm1-children/` and `w3-avm1-small/` (taken by s32-coordinator-4, 2026-12-24, Linux)

Traces of the probes these two workers had pushed by 18:20 PT, built with their own scripts, one run each. The three mouse probes ran with `run_trace.py --mouse --type-after ready`. `child_goto` is cut by the time limit after 583 lines.

## `w3-avm2-media/` (taken by s32-coordinator-4, 2026-12-24, Linux; the oracle requests of `w3-avm2-media-report.md`)

| file | what it shows |
|---|---|
| `lex_call` | equals ours |
| `ns_seek`, `ns_close`, `ns_paused_end`, `ns_end` | the first `Play.Start`, `onMetaData` come after `play()` has returned; the first `Buffer.Full` two or three frames later; `Buffer.Full` after a seek too; `play(null)` stops the stream and `time` stays; `bufferLength` is not 0; past the end while paused, `Play.Stop` comes before `Buffer.Flush`; `close()` and the rest: read the files |
| `weak_second_{10,30,60}.r1`, `.r2` | columns: `BitmapData`, owner of a bound method, function, object in a two-object cycle, dispatcher that listens to itself. The `BitmapData` key is gone in frame 1 at every frame rate, and the function stays for the whole run. So "a `BitmapData` key goes after one second" is refuted; what kept it for 30 frames in `weak_kinds` is not known |
| `netstream_seek_flv.lnx`, `.r2.lnx` | the printed time varies (0.183, 0.188), so no golden; the last `Buffer.Full` moves between runs too |

`avm2/sprite_dropTarget` could not be captured: it prints nothing before the first mouse event, and the replay needs a line to start on. The Windows run of `netstream_seek_flv` did not finish.

## `after-wave-3/` (taken by s32-coordinator-4, 2026-12-24, Flash Player 32; answers to the requests of the wave 3 and wave 4 reports)

Pictures `<name>.{lnx,win}.png`, at the quality of the test; traces `<name>.lnx.txt`, run directly. "Same" means Linux and Windows give the same picture.

| files | what they show |
|---|---|
| `auto_{width,height,return}`, `acid-text-6` (last frame), `acid-text-x` | same; the goldens are not Flash's (15,642, 7,797, 8,043, 13,110 and 21,534 channels off) |
| `acid-text-escape` | the platforms differ in 6 channels by 1; the golden is 13,844 channels off |
| `colormatrix` (`avm2/bitmapdata_applyfilter_colormatrix`) | the platforms differ in 18,892 channels (text); the golden is 178,775 channels off Linux, 18,419 of them by more than 2 |
| `lowq_scrollrect_crop` | same; our own render, the golden so far, was 1,488 channels off |
| `avm1_po3_color_matrix_live_clear`, `layer_group_filtered_child`, `avm2_layer_group_filtered_child` | same, and equal to the goldens |
| `avm1_placed_drawing_color` | same; the golden is 1 level off in 19,200 channels |
| `avm2_timeline_stroke_gradient`, `avm2_timeline_gradients` | the first is the same on both, the second differs in 3,910 channels (5 by more than 2) |
| `shape_test_v6` | `shape_test` with its version byte set to 6; same |
| `low_turned_bitmap`, `low_wide_joins` | built with `make_probes.py` here (the version without the `stage.quality` line, which fails in the wrapper); 10 and 3 channels between the platforms |
| `turned_more`, `turned_vary` | direct traces at HIGH: the lines of cells 18 to 20 and 37 to 41 are normal, so the wrapper had spoiled them |
| `drop_target` | Flash logs `TypeError: Error #1009` and `at MethodInfo-2()` once, which the golden of `avm2/sprite_dropTarget` does not have |
| `child_goto_alone` | `gotoAndStop(1)` from `_root.onEnterFrame` in a main movie: the next tick is `tick 7 in 1`, as in a child; ours goes on to frame 2 |
| `file_cancel`, `file_select` | the first line is `fileList = ` with nothing after it; then the player waits in its file dialog |
| `file_cancel_dialog` | the same with the dialog cancelled (`run_trace.py --type` with an Escape character, two equal runs): `target.fileList = ` is empty too |
| `applyfilter_kernels` | line 4 is `false`: a blur from an opaque source into a transparent target follows the rule of the other pairs |
| `applyfilter_convolution` | `applyFilter` with a plain object returns -5, not -1 |
| `filter_list_overflow`, `bevel_sample`, `glow_kernels`, `gradient_opaque`, `draw_filtered` | equal to the goldens of their `regression` rows |

Not captured: `KeyEventOrder` (the replay has no keys), `ButtonPropertiesTest` (no line to start the replay on), `avm2_parent_child_render` (the wrapper did not find its child), 3D traces at LOW.
