# s33 w1-trace-small: root gotos called as methods, and the last trace rows

Base: `origin/master` `93dea42f` (merged on 2026-12-25). Status: final.

## Verdicts

1. **`gotoAndStop(1)` from `_root.onEnterFrame`: fixed, LAND.** The new fixture fails on master and passes in both modes. No loop differed: the shared method code in `action.c` never stopped the root.
   Four more gaps found with the variants are fixed too. **They rest on Ruffle's source, not on a Flash capture**; captures are requested.
2. **Gnash input files:** `KeyEventOrder` and `DefineTextTest` pass in both modes with a corrected `input.json`. `ButtonPropertiesTest` also needs 10 trailing blanks put back in its golden.
   `flash_fixes` has an `input` kind now, with tests. No entry was added.
3. **`misc-mtasc.all/TextFieldTest`:** one line is left. Ours says 16, Flash on Linux 17, the golden 17.05. It is a golden candidate, but the row fails either way until our device-font height is fixed.
4. **`argstest-v6/7/8`: 3 lines down to 2, LAND.** There is no value on Flash's stack: we left out `_global.o`. With the Linux captures as goldens, v6 and v7 pass in both modes; v8 has no complete Linux capture.
   `global_proto_decls_delete` already has its Linux golden and is 2 `Warning:` lines short; without them it passes.
5. **`avm2/sprite_dropTarget`: passes, LAND.** No golden candidate: the golden was swapped in s32. What was left was our own suffix on error #1009, copied from Ruffle.
6. **`avm1/globals_monkeypatch`: NO-GO.** s32 did not make it cheaper.

**CI: run both modes with `categories=full`** (`swf_core.c` and AVM2 are touched).

**New files:** `ruffle-tests/tests/swfs/regression/avm1_root_goto_enterframe/{test.swf,test.toml,output.txt}`, `ruffle-tests/test_apply_flash_fixes.py`, and in this directory `w1-trace-small.patch`,
`w1-trace-small-inputs/` (three `input.json`), `w1-trace-small-oracle/` (probe generator and settings).

**The patch** also holds `ruffle-tests/apply_flash_fixes.py`, its test, `scripts/generate_upstream_reports.py`, three policy or README files under `ruffle-tests/`, and the row in `regression/README.md`.

## Before and after

Clean `origin/master` (`93dea42f`) against the delivered tree, same machine. Every row gave the same result in graphics and no-graphics. Numbers are matching lines by position / golden lines.

| row | golden and input | before | after |
|---|---|---|---|
| `regression/avm1_root_goto_enterframe` (new) | Flash, Linux | mismatch 28/83 | **pass** 83/83 |
| `avm2/sprite_dropTarget` | as graded | ruffle_matched 20/21 | **pass** 21/21 |
| gnash `argstest-v6` | as graded (Windows) | ruffle_matched 1673/2192 | ruffle_matched 2188/2192 |
| gnash `argstest-v7` | as graded (Windows) | ruffle_matched 1533/2061 | ruffle_matched 2057/2061 |
| gnash `argstest-v8` | as graded (Windows) | ruffle_matched 1906/2434 | ruffle_matched 2430/2434 |
| gnash `argstest-v6` / `-v7` | Linux capture | ruffle_matched | **pass** 2192/2192, 2061/2061 |
| `avm1/global_proto_decls_delete` | as graded | ruffle_matched 1286/4158 | same |
| `avm1/global_proto_decls_delete` | without the 2 `Warning:` lines | pass | pass |
| gnash `KeyEventOrder` | as graded | ruffle_matched 5/26 | same |
| gnash `KeyEventOrder` | corrected input | pass | pass |
| gnash `DefineTextTest` | as graded | ruffle_matched 13/16 | same |
| gnash `DefineTextTest` | corrected input | pass | pass |
| gnash `ButtonPropertiesTest` | as graded | ruffle_matched 12/23 | same |
| gnash `ButtonPropertiesTest` | corrected input | ruffle_matched 13/23 | same |
| gnash `ButtonPropertiesTest` | corrected input, 10 blanks restored | pass | pass |
| gnash `misc-mtasc.all/TextFieldTest` | as graded | ruffle_matched 7/8 | same |
| `avm1/globals_monkeypatch` | as graded | mismatch 53/306 | same |

## Regression check and canary

- **Trace gate, both modes: 896 row runs, 0 unintended changes** against the committed CI results. It ran with this patch on `2ebe3ad2`, before the last merge of master (that merge
  changed `tag.c`, `render_webgpu.c` and `verify_output.py`). After the merge, 118 row runs were repeated (all 53 `regression` rows of the gate and 6 `avm1` goto rows, both modes): 0 changes.
  Those repeats and the picture check ran on `2596f662`; the one commit after it, `93dea42f`, only removes an `#if` that was already true in both native builds. The table above was run on `93dea42f`. It holds the 412 AVM1 rows whose movie has several root frames and navigates (46 of them in
  `regression`), plus the rows that list `_global` or contain error #1009 or #1010. Only `sprite_dropTarget`, `argstest-v6/7/8` and the new fixture differ.
- **Version variants: 266 row runs (133 rows, both modes), 0 status changes.** The line counts of `argstest-*__fpN` move, because one inserted line shifts a comparison by position (`argstest-v6__fp13` 757 to 243).
  By a real diff, `__fp11` to `__fp18` are one line closer to their goldens and `__fp9`, `__fp10` one line further.
- **The gate caught one regression, now fixed:** `avm1/issue_9885`, no-graphics only, pass to mismatch (see "Mechanism").
- **Pictures:** `render_canary.py` on the 7 gate movies that render a picture: 7 of 7 identical, on the merged tree. The standing canary set was **not** run; no drawing code changed.
- `test_apply_flash_fixes.py`: 5 of 5. `apply_flash_fixes.py --check`: 188 entries in place, report coverage OK.
- **Not run:** a browser build, and any full suite.

## Expected-flip ledger

| axis | row | from | to |
|---|---|---|---|
| trace | `avm2/sprite_dropTarget` | ruffle_matched | pass |
| trace | `regression/avm1_root_goto_enterframe` | (new) | pass |
| trace | gnash `argstest-v6`, `-v7`, `-v8` and their `__fpN` rows | status unchanged | line counts move |
| pixel | none | | |

No loss is expected.

## Item 1: mechanism

**The brief's premise does not hold:** `swf.c` and `swf_core.c` gave the same wrong trace. The opcode `GotoFrame` stopped the root; the method calls `_root.gotoAndStop`, `prevFrame` and `nextFrame` left `is_playing` at 1
when the target was another frame, so the root ran on from the target.

| form, from a handler of the root or of a clip | before | after | evidence |
|---|---|---|---|
| `gotoAndStop(n)`, `nextFrame()` | the root ran on | stops on the target | Flash capture |
| two gotos in one handler | the first target's script was lost | both scripts run | Flash capture, tick 16 |
| `gotoAndPlay(n)`, `play()` | right | same | Flash capture |
| `prevFrame()` | the root ran on | stops | Ruffle's source |
| `stop()` | right | same | Ruffle's source |
| a frame past the end | nothing happened | shows the last frame, runs no script | Ruffle's source, as our opcode already did |
| `play()` on a root stopped on its last frame | froze there | goes on to frame 1 | Ruffle's source (`determine_next_frame`) |
| `NextFrame` / `PrevFrame` opcodes in a root frame script | the root ran on | stops | Ruffle's source |

- `mcRootMethodGoto` (`action.c:83800`) serves the four method forms. `actionNavRootInline` (`action.c:42208`) sends the two opcodes through `actionGotoFrame`.
- `ng_settlePendingRootGoto` (`swf_core.c:336`, `swf.c:358`) queues the first target's script before a second goto overwrites it.
- `ng_lateRootWrap` (`swf_core.c:249`, `swf.c:542`) wraps a root that plays on its last frame after that frame's script. The recompiler emits the wrap only for a root that is playing at that moment.
- `actionGotoFrame` also leaked its "skip the target's script" flag when it was clamped to the frame already shown, which silenced the next goto.
- **Deferred `GotoFrame`** (`action.c:44652`): in no-graphics, a sprite script that targets `_root` never stopped the root. That was hidden while a root on its last frame froze; with the late wrap, `issue_9885` looped.
  Both the `GotoFrame` and the `GotoFrame2` paths stop it now.
- **Browser:** these helpers sit in `swf.c` and `action.c` outside any build-specific arm, so the browser gets the same goto, stop and wrap code. That was read, not built or run. Please build it locally.
- **`tag.c` is untouched**, so there is no overlap with `w1-frame-loop`.

**Weakest point: the late wrap.** No Flash capture shows it. No graded row depends on it, and `DefineTextTest` (below) is the one place in the corpus where it could be tested. If a capture refutes it, remove the
two `if (ng_lateRootWrap())` blocks (`swf_core.c:1770`, `swf.c:1676`); nothing else depends on them except the probes.

## Item 2: the three input files

Files: `w1-trace-small-inputs/<test>/input.json`.

| test | change | upstream sha256 | result |
|---|---|---|---|
| `KeyEventOrder` | one `Wait` added at the start | `665ea256c2088564cec32b51079e2e93205d3f45c0a87831acce55bcf88858e5` | pass |
| `DefineTextTest` | the last ten events removed | `0798e6c699914f4058403f12def53e26a8ab817b87d82902d2c1072f21554ae7` | pass |
| `ButtonPropertiesTest` | `MouseMove` to 100,200 added at the end | `ed3f3608a4d56183ac13bc02b44b6ef8ac0d732c390393eebeef9df033ccd84c` | ruffle_matched; pass with the blanks |

- **`DefineTextTest`:** the ten events are five clicks on the green O, straight after the pointer has moved to 1,1 with no move back. The golden counts 2 clicks and 4 crossings, so they are not in it.
  My first correction kept them and put a `Wait` before them. It passes on master and **fails with this patch**: each click calls `play()` on the stopped last frame, and the late wrap starts a second round.
  Removing them passes with and without the patch. This is a choice between two inputs that both explain the golden on master, so the maintainer should see it.
- **`ButtonPropertiesTest`:** ten golden lines read `PASSED:  ==` where the movie prints a blank after `==`. This is the class already ruled for `ButtonEventsTest`. No Flash capture of this row backs it yet.
- **`flash_fixes`:** the script could already copy any file. The new `kind: "input"` checks that the file is a list of known events and that kind and file name agree; a bad one prints `INVALID`, is not applied, and exits 1.

**For the maintainer:** should these input files be corrected? Two rows become passes for two entries. The third needs an input entry and a golden entry.

## Item 3: `misc-mtasc.all/TextFieldTest`

Flash rounds the ascent and descent of a 12 px device font up (9.19 to 10, 2.89 to 3, plus 4 is 17); we round to the nearest. Rounding up breaks another fact: the `TextField-v*` goldens say 12 where it gives 13.
**HOLD.** Completion: AVM1 device-text layout belongs to `w1-text-rows`; it needs a height probe over several sizes on Linux. After that, the capture (`mtasc_TextFieldTest.lnx.txt`) as golden makes the row pass.

## Item 4: host order and `_global.o`

- `testing _global.o(null)` is the normal visit of a member Flash has. Gnash's imported `Dejagnu.swf` is SWF 5 and runs first, so our `_global` was built by version 5 rules, which left `o` out.
  `avm1NativeStubsInstall` (`action.c:55347`) installs it at every version now. The version-gating fixtures for SWF 5 to 10 still pass.
- **For the maintainer:** v6 and v7 can take the Linux captures of s30 (`pre-launch-oracles/native-table/from_gnash__actionscript.all__argstest-v{6,7}.lnx.txt`): two rows become passes.
- The v8 capture stops at line 111 at a file dialog. Completion: a capture that closes the dialog.
- `global_proto_decls_delete`: its golden was recorded with `--log-warnings`. Completion: the same capture without that option.

## Item 5: `avm2/sprite_dropTarget`

`avm2_throw_null_or_undefined` (`avm2_error.c:780`) added ` (accessing field: name)`. Flash prints the bare sentence (`after-wave-3/drop_target.lnx.txt`), and no golden in the downloaded suites has the suffix.
The goldens with #1009 or #1010 were re-run in both modes: no other row moved.

## Item 6: `avm1/globals_monkeypatch`

Ours has 264 lines, the golden 306; about 95 differ. One cause at many sites: objects the player makes itself (literals, functions, clips, filters, matrices, dates, file references, XML nodes) must be built with the
class a script put into `_global`. s32 did not touch those sites. **NO-GO.** Reopen if that indirection is funded as its own arc; the register already says Flash 32 cannot test the last 38 lines.

## New unclaimed leads

- `_root.gotoAndStop("label")` and the label opcode were not probed with these variants.
- `ng_queueGotoTargetScript`, `ng_settlePendingRootGoto` and `ng_lateRootWrap` are near-copies in `swf.c` and `swf_core.c`, like the code around them.

## LOCAL ORACLE REQUESTS

Build the probes with `python3 w1-trace-small-oracle/make_goto_probes.py ruffle-tests/tests/swfs/regression/_lib OUTDIR`; `*.swf` is git-ignored here.

1. **FLASH: the 13 goto probes**, trace, Linux direct. First `ef_method` and `ef_opcode`: they decide `prevFrame`, past-the-end and, at `-> play` on frame 5, **the late wrap**. Then `clip_method`, `fs_play_*`, `fs_stop1..4_*`.
2. **FLASH: `DefineTextTest` with `--mouse`**, twice: the corrected input, and the upstream input with a `Wait` before its last ten events. A second round of output in the second run proves the late wrap.
3. **FLASH: `ButtonPropertiesTest` with `--mouse`** and the corrected input, for the ten trailing blanks.
4. **FLASH: `KeyEventOrder`** with the corrected input.
5. **FLASH: `argstest-v8`** on Linux with the file dialog closed.
6. **FLASH: `global_proto_decls_delete`** on Linux without `--log-warnings`.
