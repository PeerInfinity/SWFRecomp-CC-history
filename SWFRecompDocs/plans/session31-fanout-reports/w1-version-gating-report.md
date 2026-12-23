# s31 w1-version-gating: FP32 version gating of AVM1 native members

Code baseline: `origin/master` `32a118a4` (same code as `f5e4b8a4`, on which everything was measured). Upstream Ruffle `3e5914c74`.
Files: this report, `w1-version-gating-prototype.patch`, `w1-version-gating-fixtures/`. The patch adds one new file,
`SWFModernRuntime/include/actionmodern/avm1_native_min_swf.inc` (generated).

## Verdicts

| item | verdict | price |
|---|---|---|
| `min_swf` column (70 members) + tagging | **GO** (prototype measured, kill switch `SWF_MIN_SWF=0`) | **0 corpus flips, 0 losses** on 190 no-graphics and 75 graphics rows. Only `argstest-v6/v7/v8` output moves, closer to FP32; those rows are ignored |
| hidden native slot opens on a write | **GO**, in the same patch | as above |
| clip and TextField *instance* accessors below SWF8 (`mc.blendMode`, `cacheAsBitmap`, `filters`, `opaqueBackground`, `scrollRect`, `tf.sharpness`…) | **HOLD** | no dump shows an instance read. Completion mechanism: the first block of `observers.v6/v7.swf` on FP32, then gate the MOVIECLIP get/set arms by the prototype slot, as `avm1MinSwfMcMethodHidden` does for calls |
| SWF5 states | **HOLD** | the SWF5 decls dump is 2 lines, so nothing is measured. Completion mechanism: `presence.v5.swf` on FP32 |
| exact minimum for the 12 members hidden at 8 and live at 15 | **HOLD** (coded as 9) | completion mechanism: `presence.v9/v10.swf` on FP32 |

This is a Flash-correctness change with no row yield. Its value is the native-table line counts below and SWF 6/7 behaviour in games.

### Line counts against the FP32 dumps (`diff | grep -c '^[<>]'`, no-graphics)

| corpus bytecode at SWF | `global_proto_decls` off → on | `global_proto_decls_delete` off → on |
|---|---|---|
| 6 | 328 → **195** | 132 → **96** |
| 7 | 263 → **193** | 106 → **94** |
| 8 | 224 → **202** | 75 → 75 |

`argstest` against `output.fp32.txt`: v6 2169 → 2104, v7 2274 → 2218, v8 2339 → 2331. That golden independently confirms the gating: at SWF6
it prints `undefined` for the six `System.IME` methods, `allowInsecureDomain`, and the four `Stage` members, exactly the rows of the column.

## 1. The states

`gen_avm1_native_table.py --version-dump V=FILE … --min-swf-out FILE [--states-out FILE]` derives them. The generator's existing output is
byte-identical with the new code. All 2,747 rows are in `w1-version-gating-fixtures/member_states.tsv`. Patterns with a minimum:

| v6 | v7 | v8 | v15 | rows | `min_swf` |
|---|---|---|---|---|---|
| undefined, read-only | live | live | live | 26 | 7 |
| undefined, read-only | undefined, read-only | live | live | 6 | 8 (the `System.IME` methods) |
| undefined, writable | undefined, writable | live, or undefined read-only | same as v8 | 9 + 17 | 8 |
| undefined | undefined | undefined | live, or undefined read-only | 9 + 3 | above 8, coded 9 |

- 2,250 rows are live at all four versions. 22 read undefined at all four, so they are not version gates. The rest are not listed at v6/v7
  (mostly `flash.*`, which cannot be walked while `flash` itself is hidden).
- **No member was ever absent.** Where a dump can see a parent object, it lists the member.

The 70 members:
- **7:** `PrintJob.prototype` {send, addPage, start, `__proto__`, constructor}; `MovieClipLoader.prototype` {_listeners, removeListener,
  addListener, broadcastMessage, unloadClip, getProgress, loadClip, `__proto__`, constructor}; `System.security.allowInsecureDomain`;
  `TextField.StyleSheet`; `TextField.prototype.replaceText`; `ContextMenu.prototype` {hideBuiltInItems, copy, `__proto__`, constructor};
  `ContextMenuItem.prototype` {copy, `__proto__`, constructor}; `MovieClip.prototype` {getInstanceAtDepth, getNextHighestDepth}
- **8:** `flash`; `textRenderer` {displayMode, maxLevel, setAdvancedAntialiasingTable}; `System.IME` {doConversion, setCompositionString,
  setConversionMode, getConversionMode, setEnabled, getEnabled}; `TextField.prototype` {filters, sharpness, thickness, antiAliasType,
  gridFitType}; `Button.prototype` {blendMode, cacheAsBitmap, filters, scale9Grid}; `MovieClip.prototype` {beginBitmapFill, beginMeshFill,
  lineGradientStyle, getRect, attachBitmap, scale9Grid, forceSmoothing, blendMode, transform, filters, scrollRect, opaqueBackground,
  cacheAsBitmap}
- **above 8:** `LocalConnection.prototype.isPerUser`; `Stage` {wmodeGPU, fullScreenWidth, fullScreenHeight, fullScreenSourceRect};
  `Sound.prototype.areSoundsInaccessible`; `Microphone.prototype` {setEncodeQuality, setFramesPerPacket, setCodec}; `NetStream.prototype`
  {backBufferTime, maxPauseBufferTime, getInfo}

## 2. Mechanism

FP32's version gating is the hide-bit model we already have: `ASProperty.flash_flags` with `FLASH_HIDE_MASK` (`object.c:263-278`) makes a
slot own but undefined. **No new observer code is needed for the object case; only the tags were missing.** Tags (Ruffle `property.rs`
`VERSION_N`): 7 = 0x500, 8 = 0x1000, 9 = 0x2000, 10 = 0x4000.

| observer, below the minimum | result | source |
|---|---|---|
| get, `typeof` | `undefined` | FP32 dumps |
| own | yes | FP32 dumps list it. A direct `hasOwnProperty` call: our model only, in the probe |
| for..in | listed once DONT_ENUM is cleared | FP32 dumps (the walk unhides first). Without an unhide: our model only, in the probe |
| call | a call of `undefined` | follows from the get; probe confirms on clips |
| set then get, min 7 at SWF6 | stays `undefined` | FP32 v6 dump |
| set then get, min 8 and up | reads the new value, except `System.IME` and `Sound.prototype.areSoundsInaccessible` (read-only) | FP32 v6/v7/v8 dumps |
| delete | follows DONT_DELETE; the tag does not matter | `_delete` dumps; probe adds three direct cases and a control |
| SWF8 child under a SWF6 root, SWF6 child under a SWF7 root | hiding follows the *running* movie's version | our model only; probe `mixed_*` |

**Lead 1 of `w2-rm-avm1-gnash-land-report.md`: yes, any SetMember clears the hide bits, except 0x400 at SWF6.** The dumps show it over
many classes, not only MovieClip. It also explains the read-only/writable split: the SWF6 write rule clears 0x100 and 0x1000 but keeps 0x400,
and SWF7's tag contains 0x400. Our `setProperty` and `setPropertyWithFlags` already reset `flash_flags` on overwrite. The gap was
members we hold as READ_ONLY data slots (`Stage.fullScreenWidth`): FP32 replaces the hidden accessor, we refused the write.
`avm1MinSwfOpenForWrite` fixes that for the 37 rows the dumps show opening. What 0x400 does on a write at SWF5 is unmeasured.

## 3. Prototype: functions and call sites (all in `action.c`, line numbers with the patch applied)

New functions: `avm1MinSwfOn`, `avm1MinSwfInstallHidden`, `avm1MinSwfPlaceholder`, `avm1MinSwfBits`, `avm1MinSwfOpenForWrite`,
`avm1MinSwfTagObject`, `avm1MinSwfApply` (52344–52442); `avm1MinSwfWriteKeep`, `avm1MinSwfMcMethodHidden` (77878–77903).
**`setupNativeFuncOwnProps` is not touched.**

| # | call site | what |
|---|---|---|
| 1 | end of `ensureGlobalInit` (52184) | `avm1MinSwfApply(global_object)`, after `avm1NativeTableApply` |
| 2 | end of `ensureSecondaryGlobalInit` (52863) | the same for the secondary `_global` |
| 3 | `actionSetMember`, after the receiver pop (60247) | `avm1MinSwfOpenForWrite` |
| 4 | `actionSetMember`, hidden native-stub block (60296) | clear mask from `avm1MinSwfWriteKeep()` (keeps 0x400 at SWF6) |
| 5 | `actionCallMethod`, MOVIECLIP arm (80915) | `|| avm1MinSwfMcMethodHidden(...)` |
| 6 | `actionCallFunction`, bare drawing calls (72163) | the same test |
| 7 | `initPrintJobPrototype` (45926, 45956) | hidden slots at SWF6; the `toString` stub is dropped there, because FP32 has none |
| 8 | `initTextFieldPrototype` (18470, 18481) | hidden `StyleSheet` at SWF6; tags the constructor and prototype, which can fill in late |

**Stacking with w1-avm1-lazy-proto:** a lazy installer must call `avm1MinSwfTagObject(obj, "_global.X.prototype")` right after it creates the
members, as site 8 does. Site 1 tags only what exists at the end of global init, so a prototype that becomes lazy without that call
silently loses its gating. If that slot changes the generator too, `member_states`, `min_swf_of` and `write_min_swf` are separate functions.

**Installer trap, hit and fixed.** Building a native registers its name in `function_registry`, and by-name lookups find it whatever the slot
says. Installing the real `StyleSheet` at SWF6 turned `avm1/native_objects_swf6` from pass to fail. `avm1MinSwfPlaceholder` therefore adds
an own slot holding `undefined`. Cost: after an ASSetPropFlags unhide at SWF6, those four members (`StyleSheet`, PrintJob's three) still
read undefined, where the native should appear.

## 4. Gate

Both legs are one binary with the switch off and on. The off leg is byte-identical to master on decls v6/v7/v8 and `globals_swf5/6/7`.

| set | rows | result |
|---|---|---|
| no-graphics | 190: 31 whose bytecode names a gated member, 44 family rows, 113 other gnash v5/v6, `argstest-v7/v8` | status unchanged on all (158 pass, 21 ruffle_matched, 11 failing before and after). Output differs only on `argstest-v6/v7/v8` |
| graphics | 75: the first two groups | status and output identical (64 pass, 3 ruffle_matched, 8 failing before and after) |

- Included: `global_proto_decls{,_delete}`, `global_instance_decls`, `globals_swf5/6/7/8`, `context_menu_swf6`, `native_objects_swf6`,
  `printjob_props_swf6`, regression `avm1_native*`, `avm1_asnative_mc_probe*`, `avm1_bare_depth_methods*`.
- Variant rows `<test>__<variant>` were not run separately. The runtime ignores `PLAYER_VERSION` (`variant-grading.md`), so identical output
  on the bare row means no variant can move. The `argstest` variants are ignored.
- Not run: the full suite, wasm, image comparisons.

## 5. Can SWF 6/7 games observe it?

**Yes, in principle.** These are live in ours today and become undefined, as in Flash:
- SWF 6 and below: every `MovieClipLoader.prototype` member (loadClip, addListener…). This is the most likely one to matter: a SWF6 movie
  that calls `loadClip` reaches the native in ours today and calls `undefined` in FP32. `System.security.allowInsecureDomain` as well.
- SWF 7 and below: `getRect`, `attachBitmap`, `beginBitmapFill`, `lineGradientStyle` on clips, `textRenderer.*`, `System.IME.*`.
- SWF 8 and below: the "above 8" group. `Stage.fullScreenWidth/Height/SourceRect` are the plausible ones.

A game that feature-tests (`if (mc.getRect)`) or defines its own method of that name now takes the Flash branch. Already hidden before this
patch, so no change: `flash`, `getNextHighestDepth`, `getInstanceAtDepth`, ContextMenu and PrintJob methods.

I scanned every `.swf` in the repo outside `ruffle-tests`: only `demos/ruffle-inject/bridge_inject.swf` (SWF7) names a member gated above its
version, and that is `flash`. **Game SWFs that are not in the repo were not scanned**; do that before landing.

## 6. Brief premises refuted

- "`in`": AVM1 has no `in` operator. `hasOwnProperty` and for..in are the only presence observers.
- "We model it as absent or hidden": often neither. `MovieClipLoader.prototype`, `textRenderer`, `System.IME`, `Stage.*` and `getRect`/`attachBitmap` were simply **live** in ours. `StyleSheet` and PrintJob's three methods were absent at SWF6.
- "Below its version a member is writable": false for 33 of the 70 rows, which includes every SWF7 member at SWF6.
- The dumps "per SWF version v5": the v5 file is a 2-line stub, because `_global` is undefined there. It carries no states.

## New unclaimed leads

1. **`varToDouble` does not convert strings** (`action.c:38176`): it reinterprets the string pointer's bits as a float.
   `mc.opaqueBackground = "W"` printed 143360 in one run and 0 in seven others, so output can be nondeterministic. The setter (61977) is one caller;
   others need an audit.
2. **Secondary `_global` stubs are thin.** An SWF8 child under an SWF6 root reads `PrintJob.prototype.*`, `MovieClipLoader.prototype.*` and
   `textRenderer.*` as undefined, switch on or off. A SWF8 child that loads with MovieClipLoader is the practical case.
3. `getPropertyWithPrototype` looks past a hidden slot to the next prototype, but `findPropertyStructWithPrototype` stops at it. The probe's
   "chain bit" block asks FP32 which is right.
4. `"" + obj` with no visible `toString` gives `[object Object]` in ours, while `trace(obj)` gives `[type Object]` (golden
   `printjob_props_swf6`). The patch makes this visible for `"" + new PrintJob()` at SWF6, which used to give `[type Object]`. Probe line `new PrintJob: … str=`.
5. What is left at v6 (195 lines) is not gating: the `_listeners` walk, XML.prototype as a real node, Error.prototype, Button handler slots,
   numeric slots on PrintJob.prototype, own `constructor` on some prototypes, and READ_ONLY on `System.useCodepage`/`exactSettings`,
   `_lockroot`, `tabIndex`.

## LOCAL ORACLE REQUESTS

**The SWFs are not on the branch; rebuild them first** (Python standard library only, about a second):

    cd w1-version-gating-fixtures && python3 mk_gating_probe.py . && sha256sum -c SHA256SUMS

Reason: this repo's `.gitignore` ignores `*.swf` here, and the common brief both allows SWFs in this directory and forbids `git add -f`. The
history repo's `.gitignore` does allow them, so they can be committed there when this is archived.

One FP32 Linux capture each, no input. Each ends with a `done` line. **FP32 has not run any of them.**
Our output with the patch is in `ours/*.on.txt` (`observers.*.off.txt` is the switch off).

Priority order:
1. `observers.v6.swf`, `observers.v7.swf`: decides the instance-accessor HOLD, leads 3 and 4, and the unhide and write rules.
2. `presence.v5.swf`, `observers.v5.swf`: the missing SWF5 states, and 0x400 on a write at SWF5.
3. `presence.v9.swf`, `presence.v10.swf`: 9 or 10 for the "above 8" group.
4. `mixed_v6root_v8child/test.swf`, `mixed_v7root_v6child/test.swf` (each loads `child.swf` beside it): lead 2 and the running-version rule.
5. Optional: `presence.v6/v7/v8`, `observers.v8/v9/v10`.

Regenerate the column (A = `ruffle-tests/tests/swfs/avm1`; D = `SWFRecomp-CC-history:SWFRecompDocs/plans/session30-fanout-reports/w1-local-oracles/w1-native-table`):

    python3 scripts/gen_avm1_native_table.py $A/global_proto_decls/output.txt OUT.inc \
      --delete-golden $A/global_proto_decls_delete/output.txt \
      --min-swf-out SWFModernRuntime/include/actionmodern/avm1_native_min_swf.inc \
      --version-dump 6=$D/global_proto_decls.v6.lnx.txt --version-dump 7=$D/global_proto_decls.v7.lnx.txt \
      --version-dump 8=$D/global_proto_decls.v8.lnx.txt --states-out member_states.tsv
