# s32 w2-avm1-media: NetStream seeking and closing, AVM2 summer time, Stage in full screen, two bitmap probes

Base: `origin/master` `35b262ef`, merged at the end; the before and after table was measured on `f774a516`. On the merged tree 15 of its rows were run again and gave the same results (the 8 headline tests, `Stage-v8__fp9`,
`Stage-v8__fp10` and 5 rows on class members). The before leg and the canary were not repeated there. Upstream Ruffle read at `8ac301c93`. Patch: `w2-avm1-media.patch` (source, `verify_output.py`, two fixtures).
On the branch but not in the patch: two table rows at the end of `ruffle-tests/tests/swfs/regression/README.md`, the `flash_fixes` files, the oracle probes, and `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (one entry at the end, one sentence changed in the entry
"s32 Recording hosts, stripped spaces, and NetStream events").

## New files

| file | what |
|---|---|
| `ruffle-tests/tests/swfs/regression/avm1_netstream_seek/{test.swf,square.flv,test.toml,output.txt}` | item 1; golden = FP32 capture |
| `ruffle-tests/tests/swfs/regression/avm2_date_october_clock/{create_test_swf.py,test.swf,test.toml,output.txt}` | item 3; one line of the golden is computed, not captured |
| `w2-avm1-media/flash_fixes/entries.json` | 6 ready entries for `fixes.json` (2 per Stage row, sha256 filled in) |
| `w2-avm1-media/flash_fixes/from_gnash/actionscript.all/Stage-v{6,7,8}/{output.fp32.txt,test.toml,output.recorded-on-another-host.txt}` | item 4 |
| `w2-avm1-media/oracle/{build_probes.py,ns_live_seek.swf,ns_natural_end.swf,ns_no_duration.swf,stage_fullscreen.swf,blur_zero.swf,load_bitmap.swf}` | oracle requests, item 5 included |

(`w2-avm1-media/` is in this report's directory. The patch is a `--binary` diff, so `git apply` restores the two `test.swf` and `square.flv`; they are also on the branch as real files.)

## Verdicts

| item | verdict | yield |
|---|---|---|
| 1. `seek()` | **GO** | every event and frame of the capture; new row `regression/avm1_netstream_seek` |
| 2. `close()`, FLV without `duration` | **GO**, both without a capture | no corpus row |
| 3. AVM2 summer time | **GO, but the bug is far smaller than briefed** | no corpus row; new row `regression/avm2_date_october_clock` |
| 4. `Stage-v6`, `-v7`, `-v8` | **GO** with the `flash_fixes` files | 3 rows, `ruffle_matched` to pass |
| 5. `BlurFilter(0, 0)`, `transparent` | probes only, nothing changed | - |

## Before and after

Same box, clean `origin/master` against the patch, `--mode=graphics`. Cells are status and matching lines.

| row | before | after |
|---|---|---|
| `regression/avm1_netstream_seek` (new) | output_mismatch 1/27 | pass 27/27 |
| `regression/avm2_date_october_clock` (new) | output_mismatch 29/30 | pass 30/30 |
| `from_gnash/actionscript.all/Stage-v6`, `-v7`, `-v8` | ruffle_matched 50/64 (upstream golden) | **pass 62/62** (with the `flash_fixes` files) |
| `Stage-v6__fp9`, `-v7__fp9`, `-v8__fp9` | ruffle_matched 50/62 | ruffle_matched 58/62 |
| `Stage-v6__fp10`, `-v7__fp10`, `-v8__fp10` | ruffle_matched 50/63 | ruffle_matched 50/63 |
| `from_gnash/misc-ming.all/NetStream-SquareTest` | pass 216/216 | pass 216/216 |
| `avm1/netstream_seek_flv` | pass 25/25 | pass 25/25 |
| `avm1/netstream_play_flv` | pass 21/21 | pass 21/21 |

**Gate:** 49 rows, one graphics run each before and after. Only the rows above moved, in status or in matching lines. **0 losses.** Two rows of the gate fail on master and print byte for byte the same with the patch:
`avm1/global_proto_decls` and `avm1/asnative_instrument`.

- gnash: `Stage-v5` to `-v8` with the six variant rows, `NetStream-v5` to `-v8`, `Video-v6`, `Video-v8`, `NetStream-SquareTest`.
- avm1: `netstream_*` (5), `stage_display_state`, `stage_scale_mode`, `stage_object_properties`, `stage_object_properties_swf6`, `stage_property_representation`, `video_width_height`, `video_prototype_lazy`, `globals_swf6` to `_swf8`,
  `global_proto_decls`, `asnative_instrument` (`close` is a real function now).
- avm2 and avmplus: `date`, `date_parse`, `date_set_time_out_of_range`, `netstream_flv_date`, `error_1034_debug_string`, `amf0_date_xml_reference`, and `ecma3/Date/e15_9_5_{4,10,12_1,29_1,35_1}` (US Pacific time).
- regression: the two new rows, `avm1_date_casts_us_pacific`, `avm1_version_gating_presence_swf6` and `_swf8`.

**No-graphics**, patch only: the two new rows, `NetStream-SquareTest`, `netstream_seek_flv`, `netstream_play_flv` and `Stage-v6` to `-v8` all pass.

**Render canary:** 18 of the standing tests (every avm1 and gnash member, `netstream_play_flv` added), 41 pictures, all md5-identical. **The other members were not run**: the patch touches no drawing code. No browser build was made.

## 1. `NetStream.seek()`

**The rule: a seek goes to the first keyframe at or after its target. If there is none, Flash has read the file to its end: `Seek.InvalidTime`.** `square.flv` has one keyframe, at 0, so in the capture only
`seek(0)` is valid. Owner: `action.c` `flv_seek_point`, `ns_tick_seek`.

- **Fitted on** `seek(1)` while playing (frame 24) and `seek(0)` (frame 24). **Held out:** `seek(0.5)` while paused (frame 36) and `seek(1)` on the stopped stream (frame 240). Both came out right, events and frames, without a change.
- **A second witness, not used for the fit:** the first version of upstream's `netstream_seek_flv` golden (commit `d3335f4dc`) printed `time` after each seek. Its file has keyframes every 0.667 s. `seek(0.5)`, `seek(1.5)`
  and `seek(0.5)` from 2.133 land on 0.667, 2.0 and 0.667 (printed as 0.8, 2.133 and 0.8, always two video frames further on). The last one rules out "the keyframe before the target".

The differences, sorted:

| in the capture | ours before | now |
|---|---|---|
| the seek is carried out after the frame's scripts; until then `time` stays and `bufferLength` is 0 | `Seek.Notify` inside the call | same as Flash |
| invalid target on a live stream: `Seek.InvalidTime`, `Buffer.Flush`, `Play.Stop`, `time` stays | `Seek.Notify`, played on | same |
| invalid target on a stopped stream: `Seek.InvalidTime` only | played again from the target | same |
| resuming a stopped, paused stream: `Buffer.Flush` only | nothing | same |
| `seek(0)` on it: `Seek.Notify` (old `time`), `Seek.Complete` (`time` 0), `onMetaData` again, two frames later `Buffer.Full` and `Buffer.Flush` | - | same |
| `Play.Start`, `onMetaData`, two frames later `Buffer.Full` with `Buffer.Flush` directly after it | all in frame 0, `Full` before `onMetaData`, `Flush` at the end | same, for a file with sound |
| `bufferLength` 0.104 at the start, 0.2 after a seek, 2 less `time` while playing | 2.273 less `time` | same; the 2.273 of `NetStream-SquareTest` (paused at 0) is kept |

`time` is wall clock in Flash. Ours is within 0.021 s on every line; the fixture allows 0.03 and compares events, order and frame numbers exactly.

**Where the two corpus rows stand:**

- `NetStream-SquareTest` agrees with the capture. It does not trace `Buffer.Flush` (its handler returns on that code), so it says nothing about when that comes.
- **`avm1/netstream_seek_flv` contradicts the capture.** Its lines 1 to 9 are `Play.Start`, `Buffer.Full`, `netStatusOnMetaData`; the capture has `Play.Start`, `onMetaData` in frame 0 and `Buffer.Full` in frame 2.
  Upstream commit `81740d09f` ("Change seek test output to match test harness timing") moved `Buffer.Full` up from the end of a real recording to suit Ruffle. As the brief asks, the row still passes: the old order is kept
  for an FLV **without a sound track** (`ns_tick`, one condition on `has_audio`), which no FP32 capture covers. **Completion mechanism:** request 2 below; if FP32 prints the recorded order, put that golden in `flash_fixes` and drop the condition.

**Guesses, each marked in the code:** a file up to 64 KB counts as read at once (21,482 bytes are, 79,242 are not); a seek in a file without video goes to its first sound tag; the `level` of `Seek.InvalidTime` is `error`
(the probe did not print it); a valid seek on a live stream sends `Seek.Notify` only.

## 2. `close()` and files without a duration

- `close()` (`builtin_ns_close`) ends all events; `time`, `bufferLength` and the byte counts read 0; `play()` works again afterwards. Seen on the probe `ns_live_seek.swf` with our build. What FP32 sends on `close()` is not measured.
- A file without `duration` plays to its last tag: `square.flv` without its script tag now stops at 2.273 s, not after one second.
- **That uncovered a second rule.** gnash's `audio_timewarp.flv` has no duration and jumps from 0 to 4,150.9 s; its golden reads `time` = 4151.263 seconds after the start, which the one-second limit gave us by luck.
  Flash plays the sound tag after tag, so `ns_advance_clock` skips a hole of more than one second (the limit is a guess) in a file with sound.

## 3. AVM2 summer time

`avm2_date.c` `ensure_tza` now samples January and July of the current year, like `date.c`.

**Premise refuted: dates were not "an hour off for part of the year".** The daylight offset is computed as the total offset less the standard one, so a wrong standard offset cancels in every conversion to local time. It survives only in the
instant at which local-to-UTC looks up the offset. In US Pacific time, with a clock in April, May, October or November, that changes two local hours a year: the one skipped in March and the one repeated in November. With the clock on
the 18th of any other month, nothing changes. My first fixture (an avmplus Date test under an October clock) passed on the old code too, so I replaced it.

The fixture prints `new Date(2025, 2, 9, 2, 30)`: 3:30 before, 1:30 now. 1:30 follows from ECMA-262's formula; it is not a Flash capture (request 7). The browser builds use a fixed February clock, so they never showed the bug.

## 4. `Stage-v6`, `-v7`, `-v8`

With `noScale`, each change of `displayState` sends `onFullScreen` and then `onResize`, with the screen's size and then the stage's (`action.c` `stageReportedSize`, `stageUpdateSize`, `stageResizeForDisplayState`). The FP9 recording has the
two events the other way round, so the order follows FP32. `test.toml` names the screen: `mock_screen_size = "2048x2600"` (`verify_output.py` `screen_size_defines`; a malformed value is an error).

- The key becomes a define that `action.c` reads, so only the tests that have it compile that file anew (commit `66ee80c7`); every other test keeps its command line.
- Without the key nothing changes: no `onResize` in full screen. A browser build has no key, so its `Stage.width` still does not follow the real screen.
- These tests have no `output.txt`; the graded file of the bare row is **`output.fp32.txt`**, and that is the file the entries replace. Adding an `output.txt` would change which rows exist.
- `test.toml` is shared with the `__fp9` and `__fp10` rows. None of them loses a line.

## 5. Bitmap probes

`blur_zero.swf` and `load_bitmap.swf`, nothing changed. What our build prints today, to compare with:

- `applyFilter` with `BlurFilter(0, 0)` or `(1, 1)` returns 0 and leaves the destination untouched.
- `transparent` is `false` for a JPEG, but `true` for a 24-bit lossless image (`DefineBitsLossless`), which has no alpha.

## Expected-flip ledger

**Trace, patch only:** no corpus row changes status. New passing rows: `regression/avm1_netstream_seek`, `regression/avm2_date_october_clock`.

**Trace, patch and `flash_fixes`:** `from_gnash/actionscript.all/Stage-v6`, `Stage-v7`, `Stage-v8`: `ruffle_matched` to pass.

**Diff counts that move without a flip:** `Stage-v6__fp9`, `Stage-v7__fp9`, `Stage-v8__fp9`, from 12 to 4 lines that do not match (`flash_fixes` only).

**Pixels:** none. **Losses:** none expected.

**Grade with `categories=full`** (`avm2_date.c`). No no-graphics-only code was touched.

## New unclaimed leads

- **AVM2 `NetStream` has its own implementation**, untouched here. The seek rule probably holds there too; `avm2/netstream_seek_flv` prints events this capture does not have (`SeekStart.Notify`), so it needs its own.
- `Stage.fullScreenWidth` and `fullScreenHeight` read `undefined` in our `stage_fullscreen` probe. Request 4 prints Flash's values.
- **`applyFilter` on an opaque destination can leave an alpha below 255**: `blur_zero.swf`, `alpha=false`, `BlurFilter(0, 4)`, pixel (6, 6) reads `-20f1e3d6`, that is alpha 0xDF. An opaque bitmap should always read 0xFF.
- `NetConnection.close()` does not close its streams, and `play(null)` does not stop one.

## LOCAL ORACLE REQUESTS

FP32, Linux debug projector, direct, traces, no input. Run `python3 w2-avm1-media/oracle/build_probes.py` first: it writes the three `.flv` files next to the SWFs (they are not committed).

1. FLASH: `ns_live_seek.swf`, 10 s. Live seeks among several keyframes, `seek(0)` while playing (is `onMetaData` sent again? `Seek.Complete`?), a paused valid seek, `close()`, `play()` after it, the `level` of `Seek.InvalidTime`.
2. FLASH: corpus `avm1/netstream_seek_flv`, 10 s. Is `onMetaData` printed before `Buffer.Full`, as in the capture and in upstream's first golden?
3. FLASH: `ns_natural_end.swf` (12 s) and `ns_no_duration.swf` (8 s). When `Buffer.Flush` comes on a stream that ends by itself; how long a file without a duration plays.
4. FLASH: `stage_fullscreen.swf`, 5 s, with the screen's size noted. `onResize` in all four scale modes, and `fullScreenWidth`.
5. FLASH: `blur_zero.swf`, 3 s. What `BlurFilter(0, 0)` and `(1, 1)` write, on transparent and opaque bitmaps.
6. FLASH: `load_bitmap.swf`, 3 s. `transparent` of a JPEG, a 24-bit and an opaque 32-bit lossless image.
7. FLASH: `regression/avm2_date_october_clock/test.swf` on a host in US Pacific time, any date. Line 6 should be `2025 2 9 0 1 30 55`.
