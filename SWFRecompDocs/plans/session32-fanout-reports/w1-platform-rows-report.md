# s32 w1-platform-rows: rows recorded on a Windows (or device-equipped) host

Baseline: `origin/master` `da00181c6`. Ruffle mirror: upstream `8ac301c93`. All runs `--mode=graphics`, single tests.
FP32 evidence: s28's archived captures (`session28-fanout-reports/trace-provenance/*.r1.txt` = Linux FP32,
`*.win1.txt` = Windows FP32).

**New files in this commit:** this report and `w1-platform-rows-prototype.patch` (runtime only, 13 files). No source,
`test.toml` or `fixes.json` is changed on the branch.

## Verdicts

| Step | Verdict | Price | Rows it flips |
|---|---|---|---|
| A1. `MovieClipLoader` events, missing files, `getProgress`, `_lockroot` in `with(clip)` | **GO**, in the prototype | done | **+2**: gnash `MovieClipLoader-v7`, `-v8` |
| A2. Uncaught-error text and timer stack frames | **GO**, in the prototype | done | **+1**: `avm2/uncaught_errors_stringified` |
| A3. `#1034` value spelling (AVM2) | **GO**, in the prototype | done | 18 of 19 lines of `avm2/error_1034_debug_string`; the row needs B1 |
| A4. `ASnative` table, `ASconstructor` | **GO**, in the prototype | done | 0 against the Windows golden; ours is now the Linux FP32 capture byte for byte |
| A5. `Camera.get()` / `Microphone.get()` return `null` | **GO**, in the prototype | done | 0 against the device golden; ours is now the Linux capture byte for byte |
| A6. AVM2 `SharedObject` AMF0 encoding | **GO**, in the prototype | done | 0 now; ours prints the FP32 value 50 (measured), the golden is stale (see B3) |
| A7. AVM1 player-global wrappers for `asnative_instrument` | HOLD | M | 0 alone; +1 with B2 |
| A8. `loader-events` | HOLD, belongs to `w1-avm2-loaders` | see that slot | 1 |
| B1. `mock_timezone` on `error_1034_debug_string` | maintainer's call; the setting **exists** | 1 line | **+1** (measured PASS with A3) |
| B2. Grade the no-device / libm rows against Linux FP32 | maintainer's call, **recommended** | fixes entries only | **+15** (10 need A4 or A5, 5 need no code; listed below) |
| B3. Golden 24 -> 50 in `flash_net_SharedObject` | maintainer's call, recommended | 1 entry | +1 with A6 |
| B4. `with_audio` and 27 ticks on `soundchannel_soundcomplete` | maintainer's call; the settings **exist** | 2 lines | **+1** (measured PASS) |
| C. `soundchannel_position`, `coerce_property` | NO-GO | - | - |

**The prototype alone flips 3 rows with no host setting.** The largest class (b) block does not need a host emulator:
for 14 rows our output already equals a real Flash Player 32 recording, the Linux one.

**Zero-loss check:** 58 single tests on the prototype (more than the usual 40, because two runtimes are touched): the rows
above, the gnash `String`, `Number`, `Boolean`, `Function`, `Stage`, `with` and `toString_valueOf` neighbours, the other
tests whose golden holds a `#1034` message, the timer and shared-object tests, and seven `regression` / avmplus rows. No
status got worse than the ledger. The rows that still do not pass are the target rows priced here, `Stage-v8` (14
differing lines, as at baseline) and `avm2/loader_load` (failing at baseline; its three lines are header order and a
file path). About half of the AVM1 rows ran
before A2 and A6 went in; those touch AVM2 files only. All AVM2 rows ran on the final code. Not run: a full
suite, or any no-graphics leg.

## Every differing line, sorted

Line counts are golden lines we miss at baseline.

| Row | Lines | (a) our gap | (b) host property | (c) not reproducible |
|---|---|---|---|---|
| `MovieClipLoader-v7/v8` | 118 each | **118** | 0 | 0 |
| `uncaught_errors_stringified` | 11 | **11** | 0 | 0 |
| `error_1034_debug_string` | 19 | 18 | 1: `GMT+0100` | 0 |
| `ASnative-v5` | 34 | 29 | 5: `:179` last digit of `asin(0.3)`, `:189` and `:263` count, two totals | 0 |
| `ASnative-v6..v8` | 39 each (v8 measured) | 34 | the same 5 | 0 |
| `asnative_instrument` | 131 | 129 | 2: `Camera.get()`, `Microphone.get()` return an object | 0 |
| `Camera-v6..v8` | 57 each | 0 (see note) | 57: a camera is present | 0 |
| `Microphone-v6..v8` | 31 each | 0 (see note) | 31: a microphone is present | 0 |
| `Math-v5..v8` | 5 each | 0 | 5: `pow(1, undefined)`, `pow(2, .5)`, `pow(2, -.5)`, two totals | 0 |
| `as3/Types/Number/cos` | 1 | 0 | 1: `cos(MAX_VALUE)` | 0 |
| `soundchannel_soundcomplete` | 10 | 0 | 10: a sound device (`with_audio`) and enough ticks | 0 |
| `soundchannel_position` | 64 | 0 | a sound device, for "moves at all" | 62 positions and labels out of step + 2 lines printed by the recorder |
| `flash_net_SharedObject` | 1 | our 42 is wrong | 0 | the golden's 24 is wrong too: both FP32 runs print 50 |
| `loader-events` | 17 | 17 | 0 | 0 |
| `coerce_property` | 1 | 0 | 0 | 1: `Object@ca74cb9`, an address |

Note: on a host with no device FP32 answers `null` and we answered `undefined`. That was one wrong line per row, but the
golden's own line there is about the device, so fixing it changes no status.

`ruffle_matched` ledger counts differ slightly from this table where the grader counts by line index and I count by
`diff`.

## Refutations of the standing NO-GO

1. **`MovieClipLoader` is not a platform row and not a media-loading row.** s28 filed it as "`loadClip` of local media
   with no events". No line depends on the host. Windows and Linux FP32 differ only in the number of progress events.
2. **`uncaught_errors_stringified` is not a platform row.** Linux FP32 lacks only the last line of the golden. It is the
   final line of the run, so a cut capture is a likely reason (unverified).
3. **`error_1034_debug_string` is one time-zone line on top of 18 real gaps**, and the time-zone setting already exists.
4. **`SharedObject.size` does not depend on the host path.** 50 is exactly the `.sol` size with an AMF0 body:
   37 header bytes with the 15-letter name, plus 13 for `x`. The test asks for AMF0; we ignored it and wrote AMF3 (42).
5. **`ASnative-v5..v8` is mostly table coverage.** Only 5 lines per row are Windows.
6. **`soundchannel_soundcomplete` needs no new runtime code.** The embedded-sound clock is there, behind `with_audio`.

## Mechanisms and fixes (lines are `origin/master`)

**A1, `action.c`.**
- The test replaces `MovieClipLoader.prototype.broadcastMessage` with a script function that uses `this` and
  `arguments`. `fireMCLEvent` (`:44439`) called a scripted override without binding either, so no listener ever ran.
- `builtin_mcl_loadClip` (`:44549`) assumed that a missing file without a `.swf` ending had loaded. It now reports
  `onLoadError("URLNotFound")` (`mcl_missing_is_error`).
- `builtin_mcl_getProgress` (`:44746`) answered only for numeric targets, with a hard-coded 502 (`:44790`). It now takes
  a clip reference too and reports the on-disk size (`SWF_ONDISK_SIZE`; the header size broke `avm1/mcl_getprogress`
  on my first try).
- `_lockroot` was not readable or writable inside `with(clip)`, and `_root` there ignored the clip's own root. Fixed in
  `getMCBuiltinProperty` / `setMCBuiltinProperty` and in the scope loop of GetVariable.

**A2, `avm2_error.c:570`, `avm2_display.c:4094`.** Flash asks an uncaught value for its text twice, and drops the report
when `toString` throws. `print_uncaught` did neither. `setTimeout` / `setInterval` run through AS3 code, so four frames
(`Timer/tick`, `Timer/_timerDispatch`, `SetIntervalTimer/onTimer`, `Function/...::apply`) belong under the callback.

**A3.** Nine places spelled the value of a `#1034` message by hand. They now share `avm2_sort_arg_error_str`, moved to
`avm2_error.c` and completed: class objects `Name$`, `Function`, `MC{receiver Class/method()}@`, `[]@` for any Array,
`<date>@`, a Namespace as its URI, and private classes without their namespace. The address stays our placeholder.

**A4, `action.c:8675`, `:8699`.** New natives: 102 (0, 1), 103/256 called as a function, 106 and 107 (0-2), 200 (18, 19),
251 (3, 4), 666 (1-8), 2106 (202, 204). `ASconstructor` was a stub and now works. New natives are a fresh function object
on every call, as in Flash. Not reproduced: in `asnative_instrument`, 2106/202 answers `undefined` for a name that gnash
sees as `null`, and 2106/204 answers `false` when `secure` is true. I have no rule for the first.

**A5, `action.c:47614`, `:47658`.** `get` was the shared `undefined` stub.

**A6, `avm2_amf.c:2257`.** Adds `SharedObject.defaultObjectEncoding` and `objectEncoding`, and an AMF0 body for `size` and
the stored file. The browser host hook still stores AMF3.

**A7, price only.** The test replaces `_global.ASnative` and logs what Flash's own ActionScript wrappers ask it for.
About 30 wrappers would have to look `ASnative` up at call time: NetConnection, NetStream (with its seconds-to-ms
arguments), Camera, Microphone, SharedObject, System.Product, RemoteLSOUsage, FileReference. The golden lists every call.
Completion: one table of (object, method, major, minor, argument rule), used only when the global has been replaced. The
last two lines are the device again, so the row also needs B2.

**A8, price only.** Our loaded children are constructed one frame early, before they have a name (`null` for
`instance4`), and instance numbers are off by one. All 17 lines follow from the loader's queue order.

## Class (b): for the maintainer

Nothing here is applied. Two ways to treat rows whose golden shows a Windows machine or a device:

**Option 1 (recommended): grade them against the Linux FP32 capture we already hold**, through `flash_fixes`. Our default
platform is Linux with no devices, so this states the host we already emulate. It is still a real Flash recording.
With the prototype, a `diff` of our output against the Linux capture is empty for `Camera-v6/7/8`, `Microphone-v6/7/8`,
`Math-v5/6/7/8` and `ASnative-v5/6/7/8`: **14 rows**. `Number/cos` prints the same value as Linux FP32: **15**.
`Math-*` and `cos` need no code at all (`Math-v5` and `cos` were compared at baseline; no maths code changed).
Cost: the device goldens stop being targets, so a future `Camera` object would have no graded row. Keep the Windows files
under the entry for that reason.

**Option 2: emulate the recording host with new settings.**
- *A device object* (`mock_camera`, `mock_microphone`): +6 rows, price M. The goldens give nearly all of it. The first
  `get()` adds the properties to the prototype, `get()` returns the same object each time, and `get(999)` is `null`.
  Useful in itself only if games need it; no corpus game does that I know of.
- *Windows arithmetic*: **NO-GO, there is no known algorithm.**
  - `cos(MAX_VALUE)` = 0.9057811022070704. I tried single-step reduction by pi, 2pi, pi/2 and pi/4 cut or rounded to
    20-1200 bits, by a cut 1/pi, 2/pi and 4/pi, wrong-exponent arguments, and the x87 `fprem` / `fprem1` / `fcos`
    sequences. Nothing gives it.
  - The three other odd digits (`pow(2, .5)`, `pow(2, -.5)`, `asin(0.3)`) look like the true value cut off, not rounded,
    and x87 code in round-to-zero mode gives all three. But the same Windows recording passes `Math.sin(PI/2) == 1`,
    `Math.cos(PI) == -1`, `Math.log(E) == 1` and `Math.pow(10, 1) == 10`, and that mode fails all four. So it is not
    the rule. Three hard-coded results would be a guess in the runtime.
  - Reopen if a Windows sweep of `pow` / `asin` (request 1) shows a rule.

**B1, B4: settings that exist already.** Tried on scratch copies outside the repo:
- `error_1034_debug_string` with `mock_timezone = "CET-1CEST,M3.5.0,M10.5.0/3"` and A3: **PASS**. Without a setting, the
  Linux capture is no way out: its zone is the capture machine's.
- `soundchannel_soundcomplete` with `with_audio = true` and `num_ticks = 27`: **PASS**. At 25 and 26 ticks only the first
  sound has finished: the second lasts 1044.9 ms, 25.08 frames at 24 fps. The recording simply ran longer. Passes at 28
  too. Independent of the prototype's code, though I ran it with the prototype applied.

**B3.** `flash_net_SharedObject`: **flash_fixes candidate**, golden `24` -> `50`, captures
`from_shumway__flash_net_SharedObject.r1.txt` (and r2).

If all of B is accepted: +15 (B2) +1 (B1) +1 (B3) +1 (B4) on top of the prototype's +3. **21 rows in all**, plus
`asnative_instrument` if A7 is built.

## Class (c): NO-GO

- **`soundchannel_position`.** Positions are whole 1024-sample buffers read against the recorder's wall clock (0, 0, 1, 4,
  5, 7, 9, 11, 12 ... buffers per frame). With `with_audio` ours move and end at the right place, but 53 lines still
  differ. Two golden lines were printed by the recording tool. Completion: a fresh golden that logs only monotonic
  progress; nothing in the runtime can do it.
- **`coerce_property`.** One object address. Completion: the grader could treat `@` plus hex digits as equal to the
  placeholder. That is one row and hides nothing else, but it is a grading rule, so it is the maintainer's call.

## Landing notes

- The change touches AVM2 runtime: grade with `categories=full`. No no-graphics-only code is touched.
- Shared areas edited: the `with` scope loop of GetVariable in `action.c` (near `w1-avm1-target-paths`' functions, not
  in them) and `timer_fire_entry` in `avm2_display.c` (a file `w1-avm2-loaders` edits elsewhere).
- Register: the "Platform-split rows" entry should lose `MovieClipLoader-v7/8` and `uncaught_errors_stringified`, and RvF
  "Platform splits" lists both as well.

## New unclaimed leads

- `flash.utils.Timer` listeners should probably show `EventDispatcher/dispatchEventFunction`, `dispatchEvent` and
  `Timer/tick` frames too. Ours show none (unverified; request 2).
- Inside `with(clip)`, other underscore properties (`_parent`, `_url`, `_target`) are worth checking against
  `getMCBuiltinProperty`, which had no `_lockroot`.
- `ASnative(251, n)` beyond 3 and 4, and most other majors, still return a do-nothing function.

## LOCAL ORACLE REQUESTS

1. Windows FP32, AVM1 and AVM2: print `Math.pow(x, y)` and `Math.asin(x)` for about 200 arguments, each also as
   `value - rounded constant` so the last bit shows. Only needed if the maintainer prefers option 2.
2. FP32 (either host): an uncaught error thrown in a `flash.utils.Timer` listener, and in a `setInterval` callback.
