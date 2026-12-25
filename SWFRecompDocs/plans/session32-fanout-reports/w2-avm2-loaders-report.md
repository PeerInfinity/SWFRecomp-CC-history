# w2-avm2-loaders: AVM1 children under an AVM2 parent take Flash's order

Session 32, wave 2, slot `w2-avm2-loaders`. Base `origin/master` `f774a516`; upstream Ruffle `8ac301c93`.
Runtime only (no recompiler change). **Grade it with `categories=full`.**

**Status: already on master. Do not apply the patch again.** The coordinator landed the interim version as `e3150f545` while the render canary was
running; its runtime sources equal the ones measured here. `2ef4a2be8` then replaced the LocalConnection rule after Flash captures refuted it (section 2) and added
the golden of section 3. This final version of the report adds the canary result and what those captures (`wave-1-captures/after-interim-3/`) say.
The patch file is a diff against `f774a516`, kept as the record of what was measured. The open points went to the slot `w3-avm1-children`.

**New files on this branch**

- `ruffle-tests/tests/swfs/regression/avm2_load_order/`: `LoadOrder.as`, `test.swf`, `avm1_child.swf`, `child.swf`, `data.txt`,
  `image.png`, `output.txt`, `test.toml` (the patch is a `git diff --binary`, so it carries the SWFs and the PNG too)
- in `SWFRecompDocs/plans/session32-fanout-reports/`:
  - `w2-avm2-loaders-report.md` (this file) and `w2-avm2-loaders.patch`
  - `w2-avm2-loaders-avm2_loads_avm1.golden.txt`: golden for `flash_fixes` (section 3)
  - `w2-avm2-loaders-probes/`: `build.sh`, `make_children.py`, `unload/{UnloadProbe.as,test.toml}`,
    `localconnection/{LcProbe.as,data.txt,test.toml}`. The SWFs are git-ignored; `build.sh` makes them

**Changed outside the patch's path list** (both are on master; for the policy entry, master's later wording is the one to keep): the `avm2_load_order` row in
`ruffle-tests/tests/swfs/regression/README.md` and one entry at the end of `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`.

## 0. Verdicts

| item | verdict |
|---|---|
| 1. `from_shumway/avm1movie`, `mixed_avm/avm2_loads_avm1_events` | **GO: +2 rm -> pass** |
| 1. `mixed_avm/avm2_loads_avm1_v9`, `_v10` | **kept passing**. My LocalConnection rule passed them but was **wrong**; master has the right one (section 2) |
| 1. `mixed_avm/avm2_loads_avm1` | takes Flash's order: pass -> fail with this patch alone, **pass with the golden of section 3**, which is on master |
| 2. `order.lnx.txt` | settles eight of the nine open cells; ours differed in several and now prints the capture (`regression/avm2_load_order`) |
| 3. an unloaded AVM1 child | it stops now instead of running for ever, but one frame earlier than in Flash. The new capture shows that and five other differences (section 4) |
| 4. `mixed_avm/avm1_loads_avm2` | **HOLD**, not attempted: M to L for one row. Completion mechanism: the host switch of `w1-avm2-loaders-report.md` section 4 |

## 1. What `order.lnx.txt` settles

The numbers are those of "Cells no golden decides" in the wave 1 report.

| cell | Flash | ours |
|---|---|---|
| 1. load() from `enterFrame` in tick n | delivered by the poll that ends tick n | already so |
| 2. first-tick latency | counted in ticks (also `fps_*`: 2, 12, 60 and 120 fps) | already so |
| 3. AVM2 child constructor | after `enterFrame`, before `frameConstructed` | already so |
| 4. AVM1 child scripts | after `enterFrame`, before the tick's AVM2 children are built | **changed** |
| 5. images | open and progress in the poll; added in the next tick, after `enterFrame`; `init`/`complete` after its `exitFrame`; a load from `complete` is delivered in that same tick | **changed** (all of it was in the poll) |
| 6. Loader off the stage | same timing, no `addedToStage` | already so |
| 7. mixed batch | `open`/`progress` in load() order, URLLoader included; then `render`; then the AVM1 child appears and completes; AVM2 children in the next tick, newest first | **changed** |
| 8. URLLoader | same queue as Loader, same first-tick latency | **changed** |
| 9. an unloaded AVM1 child with several frames | not in this capture; in `unload.lnx.txt` | section 4 |

Names: an AVM1Movie and an AVM2 child take the name their Loader reserved; an image takes a new one.

## 2. LocalConnection: my rule was refuted, the captures give another

**What I shipped:** a `send()` from inside the I/O poll is not refused at the call; only the delivery in the next tick checks for a listener. It was fitted to
`_v9` and `_v10` (six Windows runs), and I had marked it as not proven.

**What Flash does** (`after-interim-3/localconnection*.{lnx,win}.txt`, the probe of this slot and the coordinator's variant with a `Loader`):

- No listener at the call is an error, whoever connects later: from `enterFrame`, from `exitFrame`, and from the `complete` of a URLLoader or a Loader.
- One exception: an AVM1 child whose first script connects in the tick after its `complete` still gets the message (`_v9`, `_v10`). **Why is not known.**

So the VM of the listener does matter, against what I first concluded from `avm1/localconnection`. Master has this rule (`2ef4a2be8`), graded by
`regression/avm2_localconnection_no_listener` and `_from_complete`.

**Line 8 on Linux:** the coordinator found the cause. LocalConnection's shared memory outlives a killed player, so earlier runs disturb later ones. My guess
(two captures at the same time) was wrong. Such captures run under `unshare -Ur --ipc` now.

## 3. The golden for `mixed_avm/avm2_loads_avm1`

`w2-avm2-loaders-avm2_loads_avm1.golden.txt` = the FP32 capture (4 Linux and 3 Windows runs, one md5) plus the last line of the old golden.
The wave 1 captures did not cover that line, because they send no click. The later mouse capture (`after-interim-3/avm2_loads_avm1.mouse.lnx.txt`, Linux) equals
the whole file, so **every line is Flash's now**. Our output equals it too.

The `fixes.json` entry is on master.

## 4. An unloaded AVM1 child

`loader_drop_content` now calls `actionUnloadAvm1ChildUnderAvm2`: the playhead stops. A frame-1 script that is already due still runs once, because
Flash traces `child` after the unload (`avm2_loads_avm1_events`). The child's own `stop()` and `play()` now work too.

**The probe `unload` is captured** (`after-interim-3/unload.lnx.txt`, one Linux run). Against ours:

| | Flash | ours |
|---|---|---|
| frames after `unload()` | the child's next frame still runs in that tick (`a4`, `b4`), then nothing | nothing more runs: **one frame short** |
| `setInterval` after `unloadAndStop()` | that child's interval stops | keeps firing: **wrong** |
| `setInterval` after `unload()` | keeps firing | the same |
| `removeChild(loader)` | the child goes on | the same |
| two AVM1 loads in one poll | the **newest** completes first (`b`, then `a`) | load() order: **wrong** |
| scripts and frames of several children | newest first (`c1`, `b1`, `a1`) | load() order: **wrong** |
| `_root.onEnterFrame` of a child | fires (`a tick`) | never fires: **wrong** |
| timers against the children's frames | newest child first; some fire before the parent's `enterFrame` | load() order, after the frames: **wrong** |

`order.lnx.txt` has one AVM1 child per batch, so it could not show the order between two. All of these are in the brief of `w3-avm1-children`.

## 5. Mechanism

| what | where |
|---|---|
| tick order | `avm2_display.c:4275` `avm2_display_run_tick` |
| one queue for Loader and URLLoader | `avm2_display.c:7584` `avm2_loader_run_pending`, `:8317` `url_load_take` |
| AVM1 children appear and complete after `render` | `avm2_display.c:7709` `loader_finish_avm1_children` |
| images and AVM2 children appear in the construct phase | `avm2_display.c:7749` `loader_boot_fetched_children` |
| the poll and the harness clock | `avm2_display.c:7869` `avm2_loader_resolve_fetches` |
| frame 1 of an AVM1 child: tags at the load, scripts in the next tick | `action.c:29408` `avm1UnderAvm2RunFrame` |
| scripts and init actions wait per child | `action_queue.c:743` `actionQueueStash` |
| unload | `action.c:29588` `actionUnloadAvm1ChildUnderAvm2` |
| LocalConnection | `avm2_net.c:1717` `lc_send` (replaced on master) |

**The harness clock** changed a little: every tick that ends with a load on its way, or with a fetched child not built yet, is counted once and for good
(cap 16, as before). `loader_bitmap_transparency`, three chained images, needs it.

## 6. Before and after, same box

*Before* is a clean `origin/master` `f774a516` with the new fixture copied in. Graphics mode unless the column says otherwise.
Numbers in brackets are matching lines of expected lines.

| row | before | after | after, no-graphics |
|---|---|---|---|
| `avm2/avm1_root` | **fail** (12/58) | **fail** (18/58) | **fail** (18/58) |
| `avm2/avm1movie_addcallback_call` | pass | pass | pass |
| `avm2/large_preload_from_bytes` | pass | pass | pass |
| `avm2/large_preload_from_url` | pass | pass | pass |
| `avm2/large_preload_image_from_bytes` | pass | pass | pass |
| `avm2/loader_applicationDomain` | pass | pass | pass |
| `avm2/loader_bitmap_transparency` | pass | pass | pass |
| `avm2/loader_bytes_unknown_content` | pass | pass | pass |
| `avm2/loader_child_getdefinition` | pass | pass | pass |
| `avm2/loader_duplicate_class` | pass | pass | pass |
| `avm2/loader_duplicate_coerce` | pass | pass | pass |
| `avm2/loader_duplicate_coerce_new_domain` | pass | pass | pass |
| `avm2/loader_error_in_root_ctor` | pass | pass | pass |
| `avm2/loader_events` | pass / image fail | pass / image fail | pass |
| `avm2/loader_events_2` | pass | pass | pass |
| `avm2/loader_image` | pass / image pass | pass / image pass | pass |
| `avm2/loader_image_root` | pass | pass | pass |
| `avm2/loader_jpegxr` | pass / image pass | pass / image pass | pass |
| `avm2/loader_jpegxr_alpha` | pass / image pass | pass / image pass | pass |
| `avm2/loader_load` | **fail** (125/128) | **fail** (125/128) | **fail** (125/128) |
| `avm2/loader_loadbytes_events` | pass / image pass | pass / image pass | pass |
| `avm2/loader_loadbytes_invalid_png` | pass | pass | pass |
| `avm2/loader_loadbytes_url` | pass | pass | pass |
| `avm2/loader_loaderurl` | pass | pass | pass |
| `avm2/loader_method` | pass | pass | pass |
| `avm2/loader_noninteractive_try_click_root` | pass | pass | pass |
| `avm2/loader_reuse` | pass | pass | pass |
| `avm2/loader_try_click_root` | pass | pass | pass |
| `avm2/loader_unknown_content` | pass | pass | pass |
| `avm2/loader_unloadandstop_subclass` | pass | pass | pass |
| `avm2/loader_visibility_interactive` | pass | pass | pass |
| `avm2/loaderinfo_more` | pass | pass | pass |
| `avm2/local_connection_allow_networking` | pass | pass | pass |
| `avm2/localconnection` | pass | pass | pass |
| `avm2/localconnection_send` | pass | pass | pass |
| `avm2/mouse_pick_avm1_root` | pass | pass | pass |
| `avm2/mouse_pick_loader_avm1` | pass | pass | pass |
| `avm2/mouse_pick_scroll_rect_loader` | pass | pass | pass |
| `avm2/sandbox_type_inherited` | pass | pass | pass |
| `avm2/sandbox_type_remote` | pass | pass | pass |
| `avm2/swz` | pass | pass | pass |
| `avm2/url_loader` | pass | pass | pass |
| `from_shumway/as3-loader/LoaderTest` | pass | pass | pass |
| `from_shumway/as3-loader/events/loader-events` | pass | pass | pass |
| `from_shumway/avm1movie` | rm (1/13) | pass | pass |
| `from_shumway/flash_net_URLLoader` | pass | pass | pass |
| `from_shumway/image-loading` | pass | pass | pass |
| `from_shumway/localconnection` | pass | pass | pass |
| `from_shumway/stream1` | pass | pass | pass |
| `mixed_avm/avm1_loads_avm2` | **fail** (3/7) | **fail** (3/7) | **fail** (3/7) |
| `mixed_avm/avm2_loads_avm1` | pass | **fail** (2/14) | **fail** (2/14) |
| `mixed_avm/avm2_loads_avm1_events` | rm (8/26) | pass | pass |
| `mixed_avm/avm2_loads_avm1_loads_avm2_doabc` | pass | pass | pass |
| `mixed_avm/avm2_loads_avm1_loads_into_root` | pass | pass | pass |
| `mixed_avm/avm2_loads_avm1_v10` | pass | pass | pass |
| `mixed_avm/avm2_loads_avm1_v9` | pass | pass | pass |
| `regression/avm2_load_order` | **fail** (97/205) | pass | pass |
| `regression/avm2_loader_stub` | pass | pass | pass |
| `regression/avm2_localconnection_domain` | pass | pass | pass |

- **Wider gate, graphics, 145 rows** (69 avm2, 17 from_shumway, 12 mixed_avm, 3 import_assets, 44 regression): 139 pass, 6 mismatch.
  Against the committed CI results the only pass -> fail is `avm2_loads_avm1`. The other five fail on CI too: `avm2/avm1_root`, `avm2/bom`,
  `avm2/loader_load`, `from_shumway/esc`, `mixed_avm/avm1_loads_avm2`.
- That is the wave 1 list with today's rows, but **without `all_classes*` and `version_gating*`**, which load nothing and were left out for time.
- **Regression suite**: 44 rows near the change, 44 pass.
- **Images**: 16 of the 145 rows compare a picture. None of the 59 rows above changed its verdict.
- The committed CI results are older than wave 1 step 1. CI will therefore also show `avm2/loader_events_2`, `as3-loader/LoaderTest` and
  `as3-loader/events/loader-events` as rm -> pass. Those are step 1's, not this patch's.

**Render canary** (`render_canary.py`, the whole standing list, before against after): 251 tests, 314 pictures, **314 identical**; no trace or image status changed.
No member was added: the new behaviour is in the trace, and `avm2_load_order` grades it.

## 7. Expected-flip ledger

| row | trace | pixels |
|---|---|---|
| `from_shumway/avm1movie` | rm -> **pass** | - |
| `mixed_avm/avm2_loads_avm1_events` | rm -> **pass** | - |
| `mixed_avm/avm2_loads_avm1` | pass -> **fail** with the patch alone; **pass** with the golden, which is on master | - |
| `regression/avm2_load_order` | new row, **pass** | - |

`avm2/avm1_root` stays a mismatch and gains 6 matching lines (12 to 18 of 58). No pixel change is expected.
The results committed on master after session 32's fourth interim run show the same: all 145 rows of the wider gate
have the predicted status (140 pass, the five known mismatches).

## 8. Refuted or narrowed

- *"Resolve the LocalConnection listener at delivery for every send"* (wave 1): breaks `avm2/localconnection`.
- *"A send from the poll may wait"* (this slot): refuted by Flash (section 2).
- *"Only the frame scripts of an AVM1 child wait"* (wave 1 step 2): its init actions wait too. With step 2 they ran before `Load complete!`; the old golden hid that,
  the capture shows it.
- *"An image completes in the poll"* (wave 1 kept it): it completes one tick later.

## New unclaimed leads

All of these are in the brief of `w3-avm1-children`:

1. The differences of section 4.
2. `gotoAndPlay` / `gotoAndStop` on an AVM1 child's own root timeline is not honoured (read in the code, not graded).
3. At most 8 AVM1 children per run (`g_avm1_child_levels`), and a level is never used again after an unload.

Unclaimed: why an AVM1 child that connects late still gets a LocalConnection message and an AVM2 listener does not.

## Not done

| what | completion mechanism |
|---|---|
| `mixed_avm/avm1_loads_avm2` | the host switch (wave 1 report, section 4); also in `w3-avm1-children` |
| the differences of section 4 | `w3-avm1-children`, graded by `unload.lnx.txt` |
| browser (WASM) build | not built here. No new source file; the change is plain C in files the browser build already compiles |

## LOCAL ORACLE REQUESTS

None. The three captures this slot needed (`localconnection`, `unload`, `_v9` / `_v10` again) exist.
