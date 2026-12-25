# w3-avm2-media: AVM2 streams, weak keys and the failing AVM2 trace rows (session 32, wave 3)

Status: complete. Base: `origin/master` = `7201a51d` (merged; every row below was run again after the merge). **Grade with `categories=full`, both modes.**

## New files

In the patch:

- `ruffle-tests/tests/swfs/regression/avm2_weak_key_kinds/{create_test_swf.py,test.swf,test.toml,output.txt}`

On the branch only:

- `w3-avm2-media-oracles/build_oracles.py`: builds the eight probes asked for at the end.
- `w3-avm2-media/flash_fixes/entries.json` and `w3-avm2-media/flash_fixes/from_shumway/flash_text_TextField/{test.toml,SansMetricSubset.ttf}`: a proposal, not applied.

Docs edited on the branch, not in the patch: `NO_GO_REGISTER.md`, `ACCEPTED_DIFFS.md`, `RUFFLE_VS_FLASH_DIFFERENCES.md` (new last section),
`avm2/ignored_tests.txt`, `from_shumway/ignored_tests.txt` (comments only), `regression/README.md` (one row).

## Verdicts

| Item | Verdict | Corpus trace flips |
|---|---|---|
| 1. `NetStream` | GO, landed. The corpus has nothing left to fix; the new behaviour rests on AVM1 captures until the probes come back | 0 |
| 2. Weak keys | GO, landed. All 15 captured kinds match Flash, at a cost of 0.01% to 0.43% of instructions | 0 (+1 new regression row) |
| 3. Failing rows | One runtime bug found and fixed (`esc`, 0 to 1 of 2 lines). No row flips | 0 |
| 4. Arial's metrics | Works: `flash_text_TextField` passes in both modes. Needs the entry in `fixes.json` | +1 if the entry lands |

### For the maintainer

1. **`from_shumway/flash_text_TextField`**: may the test name a shipped face with Arial's metrics? The golden is Flash's and stays as it is; with the face all lines match.
2. **`avm2/sprite_dropTarget`**: we print two `TypeError #1009` reports for the script's own null access, and the golden has neither.
   A debug player should print them, so the golden may need them; the capture with `--mouse` (below) decides.

## Premises that did not hold

- **`avm2/netstream_seek_flv` passes on master**, 49 of 49 lines, and prints `NetStream.Seek.Complete` and `NetStream.Buffer.Full` where its golden does.
- **A `BitmapData` key does not go "when allocations start".** The probe prints the line of frame 30 before it allocates in that frame. The key goes at 1.0 s.
- **The #1009 in `esc` was not only a robustness lead.** It was a wrong `this` in one instruction.

## What changed

**`avm2_net.c`**

- `seek()` lands on the first keyframe at or after the target, in both directions. The first Flash recording of `avm2/netstream_seek_flv` (upstream commit
  `5cf005e69`) reads `time` 0.667 after `seek(0.5)` from 2.157. We read 0.667 now.
- A seek past the last keyframe sends `NetStream.Seek.InvalidTime` (level `error`), then `Buffer.Flush` and `Play.Stop` if the stream was still going.
- An ended stream plays again after a valid seek. A seek that lands at 0 sends `onMetaData` again.
- `close()` and `dispose()` did nothing; they now end the stream, and `time` reads 0.
- `bufferTime` was missing. It is now there (default 0.1) but only stored. `bytesLoaded` and `bytesTotal` give the length of the file.

**`avm2_gc.c`**

- After a mark, each unreachable key of a weak `Dictionary` is traced from itself. If the trace comes back to the key, the key is in a cycle and stays.
- An unreachable `BitmapData` key stays until a deadline that comes once a second; the deadline forces a collection.
- Limits: this runs only when the heap is under 8 MB, and looks at 20,000 objects at most in one collection. Past that, a key goes at once as before.
  A key that is not in a cycle itself but hangs from one is not held.

**`avm2_ops.c`**

- `callproplex` on a method now passes the object the name was found on as `this`; it passed null. A function in a slot still gets none.
  This is avmplus's rule, and Ruffle also calls the bound method.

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
| `regression/avm2_weak_key_kinds` (new) | mismatch (no-graphics) | **pass** 311/311 in both modes |

"Before" was measured at `2ef4a2be`. The four commits since then change filters, goldens and docs of other rows, none of the rows here.

## Gate

Run on the merged tree, each status compared with the committed CI result. No row lost anything.

- **Graphics, 85 rows:** every corpus row that names `Dictionary` (58), the AVM2 `NetStream` rows, the headline rows and 13 `regression/avm2_*` rows.
  76 pass, 4 `ruffle_matched`, 5 `output_mismatch`; the last nine are the rows of the table above. Three Stage3D pictures fail with the outlier counts they
  have on master (`stage3d_bitmap` 177, `stage3d_raytrace` 660,000, `stage3d_texture` 4,042).
- **No-graphics, 43 rows:** the `Dictionary` rows without Stage3D, `NetStream`, `esc` and the weak-key fixtures. 42 pass; `esc` is the other.
- **Not run here:** `categories=full`. That is CI's part of the gate.

- **Collector stress** (`AVM2_GC_STRESS=1`), the 33 `Dictionary` rows without Stage3D, graphics, before the merge: all pass.
- **Pictures:** `netstream_seek_flv` and `netstream_play_flv` are byte-identical before and after. No drawing code changed, so the full render canary was not run.

Instructions (cachegrind, no-graphics, whole run):

| Row | Kind | Before | After | Change |
|---|---|---|---|---|
| `regression/avm2_gc_string_concat_reclaim` | allocations | 21,326,040 | 21,327,462 | +0.01% |
| `avm2/dictionary_weak_keys` | weak keys | 31,810,716 | 31,862,389 | +0.16% |
| `regression/avm2_weak_dictionary_keys` | weak keys, many frames | 415,038,729 | 416,129,564 | +0.26% |
| `regression/avm2_weak_key_kinds` | weak keys and allocations | 1,422,360,167 | 1,428,493,229 | +0.43% (one more collection) |

## Expected-flip ledger

- **Trace, gains:** `regression/avm2_weak_key_kinds` is new and passes. `from_shumway/esc` goes from 0 to 1 matching line and stays `output_mismatch`.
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

- **AVM2 seek, close and end rules are not checked against AVM2.** They come from AVM1 captures. Completion: the probes `ns_*`.
- **`NetStream.Buffer.Full` after a seek is not sent.** The first recording has it after the second and third seek; the current golden does not, after an upstream edit.
  Sending it would fail a row that passes. Completion: a capture of `avm2/netstream_seek_flv`, then a `flash_fixes` golden.
- **`play(null)` is unchanged**, and `bufferLength` always reads 0. Completion: `ns_close`, then a buffer model.
- **One second or 30 frames** for a `BitmapData` key is a guess from one frame rate. Completion: `weak_second_*`.
- **`esc`** needs an ABC interpreter, or a build step that recompiles the bytes a test passes to `loadBytes`.

## New unclaimed leads

- The AVM1 side still sends no `Seek.Complete` or `Buffer.Full` for a seek of a playing stream (`ns_live_seek`).
- AVM2 `NetStream` lacks `soundTransform`, `checkPolicyFile`, `bufferTimeMax`, `receiveAudio`, `receiveVideo`, `play2` and `appendBytes`, among others.

## LOCAL ORACLE REQUESTS

Build the probes from the root of the repository with

`python3 SWFRecompDocs/plans/session32-fanout-reports/w3-avm2-media-oracles/build_oracles.py ruffle-tests/tests/swfs OUT`

Each probe is a directory in `OUT` with its SWF and, for `ns_*`, its video beside it. All need a trace from FP32 on Linux.

| Probe | Length | What it decides |
|---|---|---|
| `ns_seek` | 10 s | Events and `time` for seeks while playing (forward, back, to 0) and while paused |
| `ns_close` | 10 s | `play(null)`; a seek past the end while playing; `close()`, then `seek()` and `play()` on the closed stream; `dispose()` |
| `ns_paused_end` | 10 s | A seek past the end while paused, then `resume()` |
| `ns_end` | 10 s | Natural end, then seeks back. Needs the `from_gnash` mirror for `square.flv`, so it was not built or run here |
| `weak_second_10`, `_30`, `_60` | 5 s, two runs each | Does a `BitmapData` key go after one second at every frame rate? |
| `lex_call` | 1 s | `this` in `callproplex`. We print `method method [object Test]`, `function f [object global]`, `done` |
| `avm2/netstream_seek_flv` (corpus) | 10 s, Linux and Windows | Is `Buffer.Full` sent after each seek? |
| `avm2/sprite_dropTarget` (corpus) | with `--mouse` | Are the two `TypeError #1009` reports in Flash's log? |
