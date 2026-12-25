# w3-avm2-media: AVM2 streams, weak keys and the failing AVM2 trace rows (session 32, wave 3)

Status: complete, second version. It takes in the captures of the first version's oracle requests, which refuted two of its rules. Base: `origin/master` =
`5ca59214` (merged). **Grade with `categories=full`, both modes.**

## What the captures changed

| Rule of the first version | Capture | Now |
|---|---|---|
| A `BitmapData` key goes after one second | Gone in frame 1 at 10, 30 and 60 fps | The deadline is gone. The key goes at the next collection |
| A function key goes | Stays for the whole run | Stays: its `prototype` refers back to it |
| `play(null)` does nothing | Stops the stream, `time` stays | The same |
| Past the end: `Buffer.Flush`, `Play.Stop` | `Play.Stop`, then `Buffer.Flush` a frame or more later | The same, one frame later |
| `Play.Start` inside `play()` | After it, in the same frame | The same |
| No `Unpause.Notify` | Sent inside `resume()` and `togglePause()` | The same |
| `bufferLength` 0 | 2.5 s and up to one tag more | The same |

## New files

In the patch, all in `ruffle-tests/tests/swfs/regression/`:

- `avm2_weak_key_kinds/{create_test_swf.py,test.swf,test.toml,output.txt}`
- `avm2_weak_key_cycles/{create_test_swf.py,test.swf,test.toml,output.txt}`
- `avm2_callproplex_this/{create_test_swf.py,test.swf,test.toml,output.txt}`
- `avm2_netstream_events/{create_test_swf.py,test.swf,test.toml,output.txt,test_video.flv}` (the video is a copy of `avm2/netstream_seek_flv`'s, 79 KB)

On the branch only:

- `w3-avm2-media-oracles/build_oracles.py`: builds the probes, now with `drop_target`.
- `w3-avm2-media/flash_fixes/entries.json` and `w3-avm2-media/flash_fixes/from_shumway/flash_text_TextField/{test.toml,SansMetricSubset.ttf}`: a proposal, not applied.

Docs edited on the branch, not in the patch: `NO_GO_REGISTER.md`, `ACCEPTED_DIFFS.md`, `RUFFLE_VS_FLASH_DIFFERENCES.md` (new last section),
`avm2/ignored_tests.txt`, `from_shumway/ignored_tests.txt` (comments only), `regression/README.md` (four rows).

## Verdicts

| Item | Verdict | Corpus trace flips |
|---|---|---|
| 1. `NetStream` | GO, in the patch. The corpus has nothing left to fix; the events follow the FP32 captures, but for three `Buffer.Full` | 0 (+1 new regression row) |
| 2. Weak keys | GO, in the patch. Every captured kind matches Flash, but for a `BitmapData` that was the last key made. Cost: 0.01% to 0.26% of instructions | 0 (+2) |
| 3. Failing rows | One runtime bug found and fixed (`esc`, 0 to 1 of 2 lines). No row flips | 0 (+1) |
| 4. Arial's metrics | Works: `flash_text_TextField` passes in both modes. Needs the entry in `fixes.json` | +1 if the entry lands |

### For the maintainer

1. **`from_shumway/flash_text_TextField`**: may the test name a shipped face with Arial's metrics? The golden is Flash's and stays as it is; with the face all lines match.
2. **`avm2/sprite_dropTarget`**: we print one `TypeError #1009` report (two lines) for the script's own null access, and the golden does not have it.
   A debug player should print it, so the golden may need it; the capture of `drop_target` (below) decides.

## Premises that did not hold

- **`avm2/netstream_seek_flv` passes on master**, 49 of 49 lines, and prints `NetStream.Seek.Complete` and `NetStream.Buffer.Full` where its golden does.
- **A `BitmapData` key does not go "when allocations start".** The probe prints the line of frame 30 before it allocates in that frame. It was the last key made, and that is what kept it (see `avm2_gc.c`).
- **The #1009 in `esc` was not only a robustness lead.** It was a wrong `this` in one instruction.

## What changed

**`avm2_net.c`** (captures `ns_seek`, `ns_close`, `ns_paused_end`, `ns_end`)

- `seek()` lands on the first keyframe at or after the target, in both directions, and the clock runs on from the next frame.
- A seek past the last keyframe sends `Seek.InvalidTime` (level `error`) and `Play.Stop`, and `Buffer.Flush` in the next frame. On an ended stream it sends only the first.
- A valid seek makes an ended stream play again. One that lands at 0 sends `onMetaData` before `Seek.Complete`.
- A seek of a playing stream sends `Buffer.Full` in the next frame, unless another seek comes first.
- `play()` sends nothing itself; `Play.Start` comes at the end of the frame. `play(null)` stops the stream and `time` stays.
- `close()` and `dispose()` did nothing; they now end the stream, and `time` reads 0.
- `resume()` and `togglePause()` send `Unpause.Notify`.
- `Buffer.Flush` comes when the file has been read to its end, about 2.5 s before `Play.Stop`. `Buffer.Empty` comes one frame after `Play.Stop`.
- `bufferLength` reads the file ahead of the clock: `bufferTime` at the start, then 2.5 s and up to one tag more. `bufferTime` was missing (default 0.1).
  `bytesLoaded` and `bytesTotal` give the length of the file.

**`avm2_gc.c`**

- After a mark, each unreachable key of a weak `Dictionary` is traced from itself. If the trace comes back to the key, the key is in a cycle and stays.
  A function always is: Flash makes its `prototype` with it, and we make it only when it is read.
- Limits: this runs only when the heap is under 8 MB, and looks at 20,000 objects at most in one collection. Past that, a key goes at once as before.
  A key that is not in a cycle itself but hangs from one is not held.

**`avm2_ops.c`**

- `callproplex` on a method now passes the object the name was found on as `this`; it passed null. A function in a slot still gets none.
  `lex_call` shows the same in FP32.

## Before and after

Clean `origin/master` against the patch, same box, graphics mode unless noted. Lines are matching lines of all lines.

| Row | Before | After |
|---|---|---|
| `avm2/netstream_seek_flv` | pass 49/49, picture passes | the same |
| `avm2/bom` | mismatch 6/9 | the same |
| `avm2/coerce_property` | ruffle_matched 35/36 | the same |
| `avm2/loader_load` | mismatch 125/128 | the same |
| `avm2/soundchannel_position` | ruffle_matched 66/140 | the same |
| `avm2/sprite_dropTarget` | ruffle_matched 7/19 | the same |
| `from_shumway/esc` | mismatch 0/2 | mismatch **1/2** |
| `from_shumway/flash_text_TextField` | ruffle_matched, 3 lines wrong, picture fails (966 outliers) | the same |
| the same with the proposed `test.toml` and face | | **pass** in both modes; picture still fails (969 outliers) |
| `from_avmplus/ecma3/Statements/eforin_001` | mismatch 12/16 | the same |
| `from_avmplus/ecma3/Statements/eforin_002` | mismatch 0/10 | the same |
| `regression/avm2_weak_key_kinds` (new) | mismatch | **pass** 311/311 in both modes |
| `regression/avm2_weak_key_cycles` (new) | mismatch | **pass** 45/45 in both modes |
| `regression/avm2_callproplex_this` (new) | mismatch | **pass** 3/3 in both modes |
| `regression/avm2_netstream_events` (new) | mismatch | **pass** 92/92 in both modes |

"Before" was measured at `2ef4a2be` for the corpus rows and at `5ca59214` for the new ones. The commits between change filters, goldens, results and docs of other rows.

## Gate

Each status compared with the committed CI result. No row lost anything.

- **Graphics, 88 rows:** every corpus row that names `Dictionary` (58), the AVM2 `NetStream` rows, the headline rows and 16 `regression/avm2_*` rows.
  79 pass, 4 `ruffle_matched`, 5 `output_mismatch`; the last nine are the rows of the table above. Three Stage3D pictures fail with the outlier counts they
  have on master (`stage3d_bitmap` 177, `stage3d_raytrace` 660,000, `stage3d_texture` 4,042).
- **No-graphics, 46 rows:** the `Dictionary` rows without Stage3D, `NetStream`, `esc` and the new fixtures. 45 pass; `esc` is the other.
- After that run one line changed in `avm2_net.c` (a seek shows its picture at once), and every row that plays a stream was run again.
- **Collector stress** (`AVM2_GC_STRESS=1`), 35 rows, graphics: all pass.
- **Pictures:** `netstream_seek_flv` and `netstream_play_flv` have 0 outliers, as before. The first is no longer byte-identical (largest difference 16).
  No drawing code changed, so the full render canary was not run.
- **Not run here:** `categories=full`. That is CI's part of the gate.

Instructions (cachegrind, no-graphics, whole run, the *before* binaries measured again):

| Row | Kind | Before | After | Change |
|---|---|---|---|---|
| `regression/avm2_gc_string_concat_reclaim` | allocations | 21,323,498 | 21,325,304 | +0.01% |
| `avm2/dictionary_weak_keys` | weak keys | 31,807,449 | 31,859,880 | +0.16% |
| `regression/avm2_weak_dictionary_keys` | weak keys, many frames | 415,032,015 | 416,117,557 | +0.26% |

## Expected-flip ledger

- **Trace, gains:** `regression/avm2_weak_key_kinds`, `avm2_weak_key_cycles`, `avm2_callproplex_this` and `avm2_netstream_events` are new and pass. `from_shumway/esc` goes from 0 to 1 matching line and stays `output_mismatch`.
- **Trace, only if the `flash_fixes` entry lands:** `from_shumway/flash_text_TextField` goes from `ruffle_matched` to `pass`.
- **Trace, losses:** none.
- **Pixels:** no change of status.

To land the entry: copy `test.toml` and `SansMetricSubset.ttf` to `ruffle-tests/flash_fixes/from_shumway/flash_text_TextField/`, and add `entries.json`'s object to
`fixes.json`. `apply_flash_fixes.py` cannot add a new file to a test, so the `test.toml` names the face by a path into `flash_fixes/`. A face is read when the SWF is
recompiled: a local check needs `--recompile`.

## The failing rows, one by one

| Row | Still true? |
|---|---|
| `bom`, `eforin_001`, `eforin_002` | Yes. Flash's `for..in` order changes between runs of one SWF |
| `loader_load` | Yes, but its ceiling is 125, not 126. Two lines are the order. The third is `at Test/onFrame()`, which we end with `[Test.as:63]`; the golden is Ruffle's |
| `coerce_property` | It had no entry. One line prints a heap address (`Object@ca74cb9`). NO-GO, entry added |
| `soundchannel_position` | Its note called it "the next probe"; refuted. Two lines are the recorder's header, the rest are wall-clock positions of a sound device. NO-GO, entry added |
| `sprite_dropTarget` | It had no reason. See the question above |
| `esc` | The #1009 is fixed and the compiler makes its 388-byte SWF. Running that SWF is what is missing |
| `flash_text_TextField` | Refuted as "cannot": see item 4 |

## Not finished

**What the captures show and we do not do**, because `avm2/netstream_seek_flv` or `netstream_play_flv` would be lost. Upstream edited these goldens to Ruffle's timing:

| Flash | Ours | Golden in the way |
|---|---|---|
| The first `Buffer.Full` comes 0 to 3 frames after `onMetaData` | Before it, in the frame of `Play.Start` | Both have it before `onMetaData` |
| `Buffer.Full` after a seek of a paused stream | Not sent | `netstream_seek_flv` ends with such a seek and has none |
| `Seek.Complete` mostly in the frame after the seek | In the frame of the seek | `netstream_seek_flv` seeks in every frame, and has each `Complete` first |
| `Buffer.Full` between `Play.Stop` and `Buffer.Empty` | Not sent | `netstream_play_flv` has none |

Completion: a ruling to grade the two rows against Flash; their Flash output is not stable, so they would need a golden without the varying lines.

Smaller gaps:

- **`onPlayStatus`** is never called. Flash calls it after `Play.Stop`, and prints an unhandled `AsyncErrorEvent` when the client has no such method. The probes had
  none, so its argument is not captured. Completion: a probe with an `onPlayStatus` that prints it.
- **A file whose sound is longer than its video**: `ns_end` stops at 2.0 s, the last picture; we stop at 2.273 s, the last sound. `netstream_play_flv` has one picture
  at 0.025 s and a second of sound, so "stop at the last picture" cannot be the whole rule.
- **How the buffer fills** in the first two or three frames, and `bufferLength` inside `Seek.Notify`. The rate varies between runs; we fill at once.
- **The last `BitmapData` made** stays for 29 frames in `weak_kinds` and for 400 in `weak_second_60`. The same number of strings does not explain both. We drop it at
  the next collection. `avm2_weak_key_kinds` lost that column, and `avm2_weak_key_cycles` ends before that key is made.
- **`esc`** needs an ABC interpreter, or a build step that recompiles the bytes a test passes to `loadBytes`.

## New unclaimed leads

- The AVM1 side still sends no `Seek.Complete` or `Buffer.Full` for a seek of a playing stream (`ns_live_seek`).
- AVM2 `NetStream` lacks `soundTransform`, `checkPolicyFile`, `bufferTimeMax`, `receiveAudio`, `receiveVideo`, `play2` and `appendBytes`, among others.

## LOCAL ORACLE REQUESTS

Build from the root of the repository:
`python3 SWFRecompDocs/plans/session32-fanout-reports/w3-avm2-media-oracles/build_oracles.py ruffle-tests/tests/swfs OUT`

| Probe | How | What it decides |
|---|---|---|
| `drop_target` | FP32 trace, `--mouse --type-after ready`; its `input.json` is beside the SWF | Is the `TypeError #1009` report of `avm2/sprite_dropTarget` in Flash's log? It is that test's SWF with one more script, which traces `ready` before anything else |
