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
