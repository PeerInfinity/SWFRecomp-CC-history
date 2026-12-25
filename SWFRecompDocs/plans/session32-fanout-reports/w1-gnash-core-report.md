# s32 w1-gnash-core: gnash and AVM1 rows with a Flash golden and no owner

Base: `origin/master` `da00181c6`. Upstream Ruffle read at `8ac301c93`. Patch: `w1-gnash-core.patch` (source and one fixture).
Not in the patch: the `flash_fixes` files under `w1-gnash-core/flash_fixes/` and the two policy docs changed on this branch.

**Status when this was written:** the coordinator landed the interim push of this branch as `e2575013` (source, fixture, the `Date` and `NetStream-SquareTest` entries) and extended the
one-load rule to `LoadVars` from the captures of request 1. The source has not changed since that push, so nothing new needs applying. The patch is against `da00181c6` and does not apply to today's master.
**Still to land:** the `loadMovieTest` golden (section 3). **Still to do:** the `seek()` rules the new capture shows (section 5).

## New files

| file | what |
|---|---|
| `ruffle-tests/tests/swfs/regression/avm1_date_casts_us_pacific/{test.swf,Dejagnu.swf,output.txt,test.toml}` | gnash's SWF 8 `Date.as` graded against FP32's own output on a US Pacific host (in the patch) |
| `w1-gnash-core/flash_fixes/entries.json` | 7 ready entries for `fixes.json` (sha256 of the upstream files filled in) |
| `w1-gnash-core/flash_fixes/from_gnash/actionscript.all/Date-v{5,6,7,8}/test.toml` | clock and time zone of the golden |
| `w1-gnash-core/flash_fixes/from_gnash/misc-ming.all/NetStream-SquareTest/{test.toml,output.txt}` | `num_ticks` 100 to 160; one trailing space |
| `w1-gnash-core/flash_fixes/from_gnash/misc-ming.all/loading/loadMovieTest/output.txt` | nine trailing spaces |
| `w1-gnash-core/oracle/` | `build_probes.py`, 4 probe SWFs and their data files for the oracle requests |

(Paths starting with `w1-gnash-core/` are in this report's directory.)

## Verdicts

| rows | verdict | flips |
|---|---|---|
| `avm1/date` | **GO** (code) | 1, `output_mismatch` (46 lines) to pass |
| `actionscript.all/Date-v5` to `-v8` | **GO** (code + `test.toml`) | 4, `ruffle_matched` to pass |
| `actionscript.all/XML-v8` | **GO** (code) | 1, `ruffle_matched` to pass |
| `misc-ming.all/NetStream-SquareTest` | **GO** (code + `num_ticks` + one byte of the golden) | 1, `ruffle_matched` to pass |
| `misc-ming.all/loading/loadMovieTest` | **GO, golden only** (no code) | 1, `ruffle_matched` to pass |
| `actionscript.all/Stage-v6` to `-v8` | **NO-GO** as rows, priced below | 0 |

The patch alone gives 2 flips (`avm1/date`, `XML-v8`). With the 7 `flash_fixes` entries it gives 8.

## Before and after

Same box, `origin/master` `da00181c6` against the patch. Graphics and no-graphics gave the same result in every cell.

| row | before | after, patch only | after, patch and `flash_fixes` |
|---|---|---|---|
| `avm1/date` | output_mismatch (6289 of 6335 lines match) | pass | pass (no entry needed) |
| `from_gnash/actionscript.all/Date-v5` | ruffle_matched (309 of 315 lines match) | ruffle_matched (309 of 315 lines match) | pass |
| `from_gnash/actionscript.all/Date-v6` | ruffle_matched (351 of 357 lines match) | ruffle_matched (351 of 357 lines match) | pass |
| `from_gnash/actionscript.all/Date-v7` | ruffle_matched (351 of 357 lines match) | ruffle_matched (351 of 357 lines match) | pass |
| `from_gnash/actionscript.all/Date-v8` | ruffle_matched (351 of 357 lines match) | ruffle_matched (351 of 357 lines match) | pass |
| `from_gnash/actionscript.all/XML-v8` | ruffle_matched (all 465 lines, and 21 too many) | pass | pass |
| `from_gnash/misc-ming.all/NetStream-SquareTest` | ruffle_matched (137 of 216 lines match) | ruffle_matched (201 of 216 lines match) | pass |
| `from_gnash/misc-ming.all/loading/loadMovieTest` | ruffle_matched (71 of 80 lines match) | ruffle_matched (71 of 80 lines match) | pass |
| `from_gnash/actionscript.all/Stage-v6` to `-v8` | ruffle_matched (14 lines differ) | same | same |

**Gate:** 190 rows (43 gnash, 129 avm1, 18 regression), each in both modes, before and after. The rows above are the only ones that moved, in status or in matching lines; the new fixture goes from
354 of 357 matching lines to pass. **0 losses.**

- gnash: every `actionscript.all` and `misc-ming.all` row whose SWF names `Date`, `XML`, `XMLSocket`, `LoadVars`, `loadMovie`, `loadVariables`, `MovieClipLoader`, `NetStream`, `attachVideo` or `getAscii`, minus the
  families that only list class names or read a date in passing (`ASnative`, `ExternalInterface`, `Inheritance`, `Instance`, `Math`, `String`, `TextField`, `TextSnapshot`, `array`, `case`, `enumerate`, `toString_valueOf`,
  `DrawingApiTest`, `DragDropTest`, `misc-mtasc.all`).
- avm1: `date*`, `xml*`, `loadmovie*`, `load_*`, `loadvar*`, `netstream*`, `video*`, `stage*`, the key-event rows, and every row whose SWF names `Date` or `NetStream`.
- regression: 18 rows on XML, `LoadVars`, SWF 5 strings, version gating and loaded shells.
- Per-version `__fpN` rows were not run: a `--test` run grades the bare row only.

**Render canary:** the whole of `render_canary_tests.txt` (236 tests), graphics mode, clean master against the patch: **299 of 299 images identical**, no trace or image status change.

`avm2/mouse_pick_loader_avm1`, the one AVM2 row that sends `Space`, passes with the patch.

## 1. `Date-v5` to `-v8` and `avm1/date`

**Premise refuted: FP10 and FP32 do not differ here.** `…748e+19` (golden), `…424e+19` (FP32 capture) and `…919e+19` (Ruffle) are one value read in three time zones.
The value is a local time turned into UTC, and near 6.8e19 a double still resolves an hour. The proof is one build, two zones:

| `mock_timezone` | against the golden | against FP32's captures (`trace-provenance/…Date-vN.r1.txt`) |
|---|---|---|
| `CET-1CEST,M3.5.0,M10.5.0/3` | **0 lines** on v5, v6, v7, v8 | 3 lines |
| `PST8PDT,M3.2.0,M11.1.0` | 3 lines | **0 lines** on v5, v6, v7, v8 |

So no golden is swapped; the rows need the recording's zone. That zone also explains `Date.as:230` being true: the recording is recent.
`mock_date_time = 1760797473000` (18 October 2025, a few days before upstream imported the file) is arbitrary beyond being after April 2007.
The golden prints no other value that depends on the clock.

**The cast.** The year goes through a double to int32 cast (`cvttsd2si`: NaN, the infinities and anything out of range give INT32_MIN), and
the getters do their remainders on int32. `date.c`: `date_cast_i32` (:56), `date_rem_i32` (:66), `date_year_from_time` (:95), `date_make_day` (:158).
This is the arithmetic `ACCEPTED_DIFFS.md` once called undefined behaviour. All 46 differing lines of `avm1/date` follow from it, plus two smaller rules:
the UTC hour is taken half a millisecond late, and the offset is computed as a difference of times (345.0027 for huge dates). No value is hard-coded.

**A second bug found on the way.** `date_ensure_tza` (:192) sampled standard and summer time 33 days before and 148 days after "now".
That works only for a clock in February, which is what our default mock is. With an October clock it took summer time for standard time, one hour off.
It now samples the January and July of the current year. In a browser this affected every real user in a zone with summer time for part of the year.

## 2. `XML-v8`

**Flash never loses the block; it runs the handler once.** The script calls `myxml.load("gnash.xml")` twice in one frame. The SWF 5 to 7 builds of the same source
expect two `onLoad` calls and the SWF 8 build expects one, and the recordings agree. So this is neither a refused load nor a cut recording: from SWF 8, a second `load()`
on a document replaces the one that is still pending. Fix: `xml_supersede_pending_loads` (`action.c:23033`). The output equals the golden byte for byte.

The golden cannot show which of the two loads survives, because both ask for the same file. FP32 has since answered (`wave-1-captures/two_loads_swf{6,7,8}.lnx.txt`): the later one, as in the patch,
and `LoadVars` follows the same rule. The patch leaves `LoadVars` alone; the coordinator added that part.

## 3. `loadMovieTest`

Our nine lines differ by one trailing space each. The movie prints the literal `" , obtained: "` followed by an empty value, and the golden has no trailing space anywhere.
Its `test.toml` says the test was edited. FP32 does keep trailing spaces: line 141 of its `NetStream-SquareTest` capture ends in one, and that golden lost it too.
There is no capture of these nine lines themselves, because they need mouse clicks.

## 4. `Stage-v6` to `-v8`

| golden | resizes it records |
|---|---|
| fp9 | 3063x1333 (entering full screen), 640x480 (leaving) |
| fp10 | 656x539, 3063x1333, 640x480 |
| fp32 (the bare row) | 656x539, 3063x1333, 640x480, 640x480 |
| FP32 Linux capture (`trace-provenance`) | 2: its own screen size, 640x480 |

- **A deterministic player can print two of the four:** in `noScale`, each change of `displayState` fires `onResize`, with the screen's size and then the stage's.
- 656x539 and the second 640x480 come from the window manager of the recording. The same player on another machine does not print them.
- The bare row therefore cannot pass by a rule. The last lines (`rscount`, the totals) count the resizes, so every line hangs on the full sequence.
- **Price of a scripted sequence:** a `test.toml` key listing the resizes, about 60 lines in `verify_output.py` and `action.c:62830-62930`; it would flip 3 bare rows and 6 variant rows.
  It would replay the golden back to itself, so I advise against it.
- **Price of the rule:** about 40 lines and a screen-size setting. It flips no bare row; the 3 `__fp9` rows would pass with a 3063x1333 screen.
- **Completion mechanism:** replace the bare golden with the FP32 Linux capture (2 resizes) through `flash_fixes`, add a `mock_screen_size` key, and implement the rule. 3 bare rows. Your call,
  because it swaps one real Flash recording for another.

## 5. `NetStream-SquareTest`

Every differing line is decided by the file or by a rule; none is timing noise. FP32's own capture (no keys sent) equals the first 193 lines of our output exactly.

| cause | lines | fix |
|---|---|---|
| `Video.prototype` lacks `smoothing` and `deblocking` | 4 | defined with `width` and `height` (`videoDefineLazyProps`) |
| `onMetaData` got a hand-made object with 4 keys | most | the script tag's own AMF0 value, read by the existing reader: an Array with all 11 keys (`ns_dispatch_onMetaData`) |
| a paused stream sent `Buffer.Full` | 1 | sent when it is resumed (`ns_tick`) |
| `bufferLength` was a stub | 2 | last tag's time minus the position |
| `Key.getAscii()` returned the key code (80 for "p") | 2 | the character, which the event line already carried; `Space` was missing from `verify_output.py`'s table |
| a finished stream could not be played again by `seek()` | the end | `builtin_ns_seek` restarts it: `Buffer.Full`, `Seek.Complete`, no `Seek.Notify`; `Buffer.Empty` comes a tick after `Play.Stop` |
| `this` was not bound in `onStatus` and `onMetaData` handlers | 5 | `ns_call_handler` binds the stream |
| 100 ticks end inside the second playback | the end | `num_ticks = 160` |

**The `seek()` rule is only as good as this one golden, and FP32 is richer.** `wave-1-captures/ns_seek.lnx.txt` (request 2, captured after the patch) shows, on the same `square.flv`:

- Events come after the script that called `seek()`, not inside the call. Ours sends `Seek.Notify` inside it.
- `square.flv` has one keyframe, at 0. `seek(1)` and `seek(0.5)` find none to go to: `Seek.InvalidTime`, `Buffer.Flush`, `Play.Stop`, and the stream stands still. We never send `Seek.InvalidTime`.
- `seek(0)` from that `Play.Stop` gives `Seek.Notify`, `Seek.Complete`, `onMetaData` again, then `Buffer.Full`. The SquareTest golden has `Buffer.Full`, `Seek.Complete`, no `Seek.Notify`, and one `onMetaData` in all.
  The two differ in how the stream came to stop (a refused seek here, the end of the file there), and perhaps in player version. The capture never reaches a natural end, so it does not decide between them.
- While playing, `bufferLength` is the last *video* tag's time (2.000) minus the position; ours uses the last tag of any kind (2.273), which is what the paused golden prints.
- **Completion mechanism:** a second probe that lets the file end by itself and then seeks, on a file with several keyframes (`avm1/netstream_seek_flv/test_video.flv`). Then deferred seek events, a keyframe search
  and `Seek.InvalidTime` in `builtin_ns_seek` and `ns_tick`, about 60 lines. No corpus row flips; it matters to players with a seek bar.
The values of `smoothing` and `deblocking` are the documented defaults; only their presence is measured, and the renderer does not read them.

**Overlap with `w1-gnash-input`:** `parse_key_line` in `input_events.c` and `swf_core.c`, two assignments in each, and one table entry in `verify_output.py`. It is separable; without it only
`NetStream-SquareTest` stays behind.

## Expected-flip ledger

**Trace, patch only:** `avm1/date`, `from_gnash/actionscript.all/XML-v8`. New passing row: `regression/avm1_date_casts_us_pacific`.

**Trace, patch and `flash_fixes`:** also `from_gnash/actionscript.all/Date-v5`, `Date-v6`, `Date-v7`, `Date-v8`, `from_gnash/misc-ming.all/NetStream-SquareTest`,
`from_gnash/misc-ming.all/loading/loadMovieTest`.

**Diff counts that move without a flip:** `XML-v8__fp9` (35 to 14 differing lines), `Date-v5__fp9` to `Date-v8__fp9` (older player, not work).

**Pixels:** none expected. **Losses:** none expected.

Run no-graphics as well: `swf_core.c` changed. `categories=all` is enough, the AVM2 half is untouched except that a `Space` key event now carries character 32
(one AVM2 test sends `Space`: `avm2/mouse_pick_loader_avm1`).

## New unclaimed leads

- **`avm2_date.c:249`** has the same February-only sampling of summer time. AVM2 dates are an hour off for part of the year in the browser. Same three-line fix; needs `categories=full`.
- **`NetStream.close()` is a stub**: a closed stream keeps sending events.
- **`seek()` during playback does not move `time`**, and never fails: see the capture in section 5.
- An FLV without a `duration` is played for one second.
- `Video.smoothing` could drive the sampler; nothing in the corpus tests it.

## LOCAL ORACLE REQUESTS

FP32, Linux debug projector, direct. `w1-gnash-core/oracle/build_probes.py` rebuilds the probes.

1. `two_loads_swf6/7/8.swf`: **answered** (section 2).
2. `ns_seek.swf`: **answered** for refused seeks and for a seek from a refused stop; the natural end is still open. **New request:** `avm1/netstream_seek_flv/test_video.flv` (6.5 s, a keyframe every 0.67 s) played to its end,
   then `seek(0)` in the first `Play.Stop`, printing every event with `time`. In `ns_seek()` of `build_probes.py`: change the file name, drop the steps at frames 24, 36 and 48, and move the last two past frame 420.
3. **Open:** `loading/loadMovieTest` with the clicks of its `input.json`. It confirms the nine trailing spaces.
