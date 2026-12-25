# s32 w3-avm1-small: XMLNode, fileList, string targets, method scope, blurs without room

Base: `origin/master` `7201a51d` (merged at the end; the measurements below, except the one marked, were made on `2ef4a2be`). Patch: `w3-avm1-small.patch` (a `--binary` diff, so `git apply` restores the SWFs). AVM1 runtime only: `categories=all` is enough.
Flash captures below without a path are in `SWFRecomp-CC-history:SWFRecompDocs/plans/session32-fanout-reports/wave-1-captures/w3-avm1-small/`; the coordinator made them from this
slot's probes while it was running, and they changed four of its rules.

**New files**

| file | what |
|---|---|
| `ruffle-tests/tests/swfs/regression/avm1_native_instances_v6`, `_v8`, `_v15` | item 1; goldens = FP32 `gi_probe_v*.lnx.txt` |
| `ruffle-tests/tests/swfs/regression/avm1_string_targets_swf6`, `_swf8` | item 4; goldens = FP32 |
| `ruffle-tests/tests/swfs/regression/avm1_method_scope_swf5`, `_swf6`, `_swf7`, `_swf8` | item 5; goldens = FP32 |
| `ruffle-tests/tests/swfs/regression/avm1_blur_no_pass_and_edges`, `avm1_blur_edges_q1`, `_q2` | item 6; goldens = FP32 |
| `ruffle-tests/tests/swfs/regression/avm1_product_launch` | item 7; golden = FP32 |
| `SWFRecompDocs/plans/session32-fanout-reports/w3-avm1-small-probes/*.py` | the scripts that build the probe SWFs (not in the patch) |

(Each fixture: `test.swf`, `output.txt`, `test.toml`.) Changed: `action.c`, `avm1_filter_kernels.c`. **Not in the patch, take them from the branch:** `regression/README.md` (six rows)
and the entry at the end of `RUFFLE_VS_FLASH_DIFFERENCES.md`.

## Verdicts

| item | verdict | gain |
|---|---|---|
| 1. `new XMLNode()`, `fileList` | **GO** | all six probes match; +3 regression rows; **2 avm1 rows lost** (goldens not from Flash, below) |
| 2. `globals_monkeypatch` | **NO-GO stands** (`NO_GO_REGISTER.md` row 35) | none; price below |
| 3. four `ruffle_matched` rows | **no code change**; two need a changed `input.json`, one a changed golden, one stays accepted | none now |
| 4. string targets | **GO**, confirmed by Flash | +2 regression rows |
| 5. caller's locals | **GO**, confirmed by Flash, which also does it in SWF 5 and for `new f` | +4 regression rows; +0.25% on a loop of nothing but method calls |
| 6. alpha below 255 | premise refuted; the real fault was at the edges: **GO** | +3 regression rows |
| 7. `launch()` | **GO** | +1 regression row |
| 7. `NetConnection.close()`, `play(null)`, `Stage.fullScreen*` | **NO-GO: ours was right in all three** | none |

## Before and after

Before = a clean `origin/master` worktree, after = the patch, same box. At -O2, graphics and no-graphics gave the same status in every row, except where the mode is named.

| row | before | after |
|---|---|---|
| `gi_probe_v6`, `_v7` (v6 is a new row) | output_mismatch, 4 lines | **pass** |
| `gi_probe_v8`, `_v9`, `_v10`, `_v15` (v8, v15 are new rows) | output_mismatch, 6 lines | **pass** |
| `avm1_blur_no_pass_and_edges` | output_mismatch | **pass** |
| `avm1/globals_monkeypatch` | output_mismatch | output_mismatch, same output |
| `avm1/movieclip_library_state_values` | ruffle_matched | ruffle_matched |
| gnash `KeyEventOrder`, `ButtonPropertiesTest`, `TextFieldTest` | ruffle_matched | ruffle_matched |
| `avm1/file_reference_list_browse_cancel` | pass | **output_mismatch** (lines 1 and 4) |
| `avm1/file_reference_list_browse_select` | pass | **output_mismatch** (line 1) |

The rows made from the later captures. Their *before* was run at -O0, no-graphics only; *after* at -O2 in both modes.

| row | before, lines wrong | after |
|---|---|---|
| `avm1_method_scope_swf5` / `_swf6` (`_swf7`, `_swf8` also fail) | 6 of 18 / 6 of 21 | **pass** |
| `avm1_string_targets_swf8` (`_swf6` also fails) | 60 of 107 | **pass** |
| `avm1_blur_edges_q1` / `_q2` | 38 / 45 of 77 | **pass** |
| `avm1_product_launch` | 3 of 13 | **pass** |

## Gate

- **No-graphics, 1,025 AVM1 rows at -O0** on the final code: every regression AVM1 row, every row naming a changed function, and every avm1 and gnash row whose timeline has two functions and a method call.
  Against interim 3, the only rows that got worse are the two priced above. `GradientFillTest` and `movieclip_hittest_shapeflag` fail in the *before* tree too.
  `global_instance_decls`, `TextFormat-v7`, `-v8` and `argstest-v6` to `-v8` read better than in interim 3, but do so in the *before* tree as well: they are not this patch's.
- **Graphics:** 147 rows at -O0 on the final code (every row whose SWF names `setMask`, `setFocus`, `startDrag`, `XMLNode`, `FileReference` or `applyFilter`): 143 pass. The four that fail are the two priced rows, `globals_monkeypatch` and
  `movieclip_hittest_shapeflag`, which fail in interim 3 too. No picture check failed.
- **Render canary:** the 68 members of the standing list in avm1, gnash and regression, 91 pictures, all identical. The other members (visual, shumway, AVM2) were not run.
- **Instructions (callgrind, -O2):** `avm1/as2_oop` 6,367,097 before, 6,367,084 after. A loop of 100,000 method calls: 1,996,338,857 before, 2,001,335,703 after (+0.25%).
- **On `7201a51d`**, whose filter arithmetic changed after the runs above: the 13 new rows and the 13 other rows with `applyFilter` pass in both modes at -O0, pictures included. Nothing else was run again there.
- No browser build was made.

## 1. `new XMLNode()` and `fileList`

With fewer than two arguments the constructor makes no node: a plain object that inherits from `XMLNode.prototype`. `super()` with fewer than two arguments does the same; that path has no capture.
`fileList` starts as an empty array.

**Price:** the goldens of `file_reference_list_browse_cancel` and `_select` say `fileList = undefined`. Upstream wrote them for its test harness's dialogs (commit `476fcd0cb`); the Flash
captures for SWF 8, 9, 10 and 15 show an empty array. Both are `flash_fixes` candidates for line 1. Line 4 of `_cancel` (after a cancelled dialog) has no capture.

## 2. `globals_monkeypatch`

It had been looked at: `NO_GO_REGISTER.md` row 35 and `w2-avm1-paths-report.md` §5, which counts 104 of 306 lines missing. The golden equals the FP32 capture except for the last 38 lines
(file dialogs, an XML walk, XMLSocket). To pass, four things are needed together: literals (`{}`, `[]`, functions) built through a replaced `_global` class; about 20 native
constructors doing the same (`scrollRect`, `transform`, `filters`, `TextFormat`, `SharedObject`, XML children); timeline objects made by replaced classes; and file lists and dates. This patch changes none of its output.

## 3. The four `ruffle_matched` rows

| row | finding | completion mechanism |
|---|---|---|
| `movieclip_library_state_values` | `_xmouse = 21` is the recording host's pointer; FP32 prints 0, as we do. `ACCEPTED_DIFFS.md` stands | none |
| `KeyEventOrder` | two lines missing. With one more `Wait` at the start of `input.json` it passes (tried, no-graphics) | `flash_fixes` entry for `input.json`: the maintainer's decision |
| `ButtonPropertiesTest` | passes with a last `MouseMove [100, 200]` in `input.json` and ten stripped trailing blanks restored in the golden (tried) | the same, for both files |
| `TextFieldTest` | golden 17.05; the FP32 Linux capture (`wave-1-captures/mtasc_TextFieldTest.lnx.txt`) says **17**; ours says 20.3 | below |

`TextFieldTest`, HOLD: `applyAutoSize` measures a field without a font in the builtin face, not in the one the host declares (`tfDefaultDeviceFontId`). The capture fits ascent and descent each rounded
up to a pixel (10 + 3 + 4). That rule disagrees with older gnash `TextField-v*` goldens (`textHeight` 12, not 13), so it needs a capture of `textHeight` with the test's `fonts.conf`. The row also needs 17 in its golden.

## 4. Targets given as strings

One resolver, `resolveStringTarget`, now serves all three. Before, only dot paths, `/` and `_level0` found a clip; now slash and colon paths, `a/../a` and variables holding a clip do too, and
`A/CHILD` in SWF 6 only. All 26 paths match Flash for `setMask` and `setFocus`, the "Parameters of primitive types" line included.
**The drag lines of the capture do not test the resolver:** Flash moved nothing for any path, because the probe starts and stops the drag in one script. That is a rule of its own, now followed
(`actionEndDrag` no longer moves the clip). Which paths `startDrag` accepts, and that `""` drags the current clip, follow Ruffle's source and remain unmeasured.

## 5. The caller's local variables

`f()`, `o.m()`, `"s".m()`, `(5).m()`, `k.m()` on a clip, `f.call` and `new f` all hide them. I had left SWF 5 callers and `new f` alone; Flash hides the locals there too, so both changed.
`new o.f()` goes through `actionNewMethod`, which I did not change or probe: a lead.

## 6. `applyFilter` and alpha

Forcing 0xFF would be wrong: FP32 reads `0x6B640005` from an opaque target (`regression/avm1_applyfilter_blur`). The wrong alpha came from the edges. Flash's rule, exact for every pixel of 18 captured cases:

- If the whole rim fits on any one side of the target, the outside is empty (what we did always). At quality 2 with blur 4 the rim is 5: room 4 is too little, room 5 is enough.
- Otherwise the blur runs inside the target's own area: every pass, first all along x and then all along y, reads the outermost pixels again beyond the edge, and the blur is at most half the target's width and height.
- Blur 0 or 1 in both directions copies the source.

**Held back on purpose:** a source and target of which only one is opaque keep the old edges. No capture covers them, and `regression/avm1_applyfilter_kernels`, whose golden was worked out by hand, expects the old result
for an opaque source and a transparent target of the same size. I expect Flash to treat all pairs alike and that golden to be wrong: request 1.

The AVM2 path is unchanged. `avm2/bitmapdata_applyfilter_destpoint_edges` (Flash golden) always has room on a side, so it does not contradict the rule; whether AVM2 follows it is a lead.

## 7. The rest

- `System.Product.launch()` is false for a missing product; `validate()` stays true.
- `NetConnection.close()` sends `Connect.Closed` and the stream plays on. `play(null)` and `play(false)` do nothing to a playing stream. Ours already did all of that.
- `Stage.fullScreenWidth` and `fullScreenHeight` read undefined in Flash too (`stage_fullscreen.lnx.txt`).

## EXPECTED-FLIP LEDGER

| row | axis | expected |
|---|---|---|
| the 13 new regression rows listed at the top | trace, both modes | new, pass |
| `avm1/file_reference_list_browse_cancel`, `avm1/file_reference_list_browse_select` | trace, both modes | pass → **output_mismatch** |
| every other row | trace | unchanged |
| every row | pixel | unchanged |

## New unclaimed leads

- `nc_close.lnx.txt` against ours: `NetStream.bufferLength` stays near 2.5 s in Flash and is the whole rest of the file in ours; `Buffer.Full` comes two frames after `Play.Start`, not at once; `time` keeps its old value until a new `play()` has started.
- Does AVM2 `applyFilter` follow the rule of item 6? Do Glow and DropShadow, in either VM?
- `new o.f()` still sees its caller's locals in ours.

## LOCAL ORACLE REQUESTS

1. FLASH: `ruffle-tests/tests/swfs/regression/avm1_applyfilter_kernels/test.swf`, trace, 1 frame, direct. Line 4, `blur edge a<255`: true or false? If false, drop the transparency test in `avm1_filter_kernels_apply` and correct the golden.
2. FLASH: `startDrag` with a string target, with frames and pointer movement between start and stop, for the paths of `build_string_targets.py`. **No SWF is ready**; that script needs the drag spread over frames first.
3. FLASH: `avm1/file_reference_list_browse_cancel`, trace, with a hand that cancels the dialog: `fileList` afterwards.
4. FLASH: gnash `KeyEventOrder` and `ButtonPropertiesTest` with keys and mouse replayed (`run_trace.py --mouse`), to support the `input.json` changes of item 3.
