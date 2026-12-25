# w2-avm2-loaders: AVM1 children under an AVM2 parent take Flash's order

Session 32, wave 2, slot `w2-avm2-loaders`. Base `origin/master` `f774a516`; upstream Ruffle `8ac301c93`.
Runtime only (no recompiler change). **Grade it with `categories=full`.**

**New files on this branch**

- `ruffle-tests/tests/swfs/regression/avm2_load_order/`: `LoadOrder.as`, `test.swf`, `avm1_child.swf`, `child.swf`, `data.txt`,
  `image.png`, `output.txt`, `test.toml` (real files; the text patch cannot carry the binaries)
- in `SWFRecompDocs/plans/session32-fanout-reports/`:
  - `w2-avm2-loaders-report.md` (this file) and `w2-avm2-loaders.patch`
  - `w2-avm2-loaders-avm2_loads_avm1.golden.txt`: golden for `flash_fixes` (section 3)
  - `w2-avm2-loaders-probes/`: `build.sh`, `make_children.py`, `unload/{UnloadProbe.as,test.toml}`,
    `localconnection/{LcProbe.as,data.txt,test.toml}`. The SWFs are git-ignored; `build.sh` makes them

**Changed outside the patch's path list, take them from the branch:** the `avm2_load_order` row in
`ruffle-tests/tests/swfs/regression/README.md` and one entry at the end of `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`.

## 0. Verdicts

| item | verdict |
|---|---|
| 1. `from_shumway/avm1movie`, `mixed_avm/avm2_loads_avm1_events` | **GO: +2 rm -> pass** |
| 1. `mixed_avm/avm2_loads_avm1_v9`, `_v10` | **kept passing**. The LocalConnection rule is fitted to these two goldens, not proven (section 2) |
| 1. `mixed_avm/avm2_loads_avm1` | takes Flash's order: **pass -> fail until the golden of section 3 lands**, then pass. Land both together |
| 2. `order.lnx.txt` | settles eight of the nine open cells; ours differed in several and now prints the capture (`regression/avm2_load_order`) |
| 3. an unloaded AVM1 child | it stops now. No capture says how long a child with several frames runs on: **probe written, not captured** |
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
| 9. an unloaded AVM1 child with several frames | not in the capture | section 4 |

Names: an AVM1Movie and an AVM2 child take the name their Loader reserved; an image takes a new one.

## 2. LocalConnection: a send from inside the I/O poll is checked at delivery

`avm2_net.c` `lc_send`: a `send()` normally fails when no listener exists at the call. When it runs inside the I/O poll
(`avm2_loader_is_polling`), only the delivery in the next tick checks.

- `_v9` and `_v10` send from `complete`, which is in the poll. The child connects in its script of the next tick, and that tick delivers.
- `avm2/localconnection` sends and connects in one ordinary handler, and still gets `level: "error"`.

What does **not** separate them: the listener's VM (`avm1/localconnection` also gives `error` for a send before `connect()` in one handler), the domain
(the same in all three), and the parent's SWF version.

**What is known and what is not.** The rule reproduces two goldens (six Windows runs). It is not the only rule that would: "any listener
that connects within one tick" fits them as well, if the sections of `avm2/localconnection` are read as same-tick only. The probe `localconnection` tells the two apart
(cells `next` and `exit` against `poll1`). On Linux line 8 is unstable, so a race is also possible.

**A guess about the unstable Linux line (not verified):** `_v9` and `_v10` use the same channel name, `mixed_avm_v9-connection`, and LocalConnection is shared
by all players on a machine. Two captures running at the same time would steal each other's messages: line 8 twice in one, never in the other. A serial rerun settles it.

## 3. The golden for `mixed_avm/avm2_loads_avm1`

`w2-avm2-loaders-avm2_loads_avm1.golden.txt` = the FP32 capture (4 Linux and 3 Windows runs, one md5) plus the last line of the old golden.
**The last line, `onmousedown at 10, 10!`, is in no capture** (the oracle sends no click). Our output equals the file.

```json
{
 "test": "mixed_avm/avm2_loads_avm1",
 "file": "output.txt",
 "upstream_sha256": "ae941401c489cba3563f78db38fb87bb26c47ed2a04a8370733af1aad0386b8d",
 "fix": "mixed_avm/avm2_loads_avm1/output.txt",
 "evidence": "Flash Player 32: SWFRecomp-CC-history:SWFRecompDocs/plans/session32-fanout-reports/wave-1-captures/avm2_loads_avm1.* (4 Linux and 3 Windows runs, identical). The last line needs a mouse click and is not covered by a capture.",
 "reason": "Flash prints `Load complete!` before the child's first script runs; the golden has Ruffle's order.",
 "rvf": "RUFFLE_VS_FLASH_DIFFERENCES.md: s32 w2-avm2-loaders"
}
```

After adding it, run `scripts/generate_upstream_reports.py`.

## 4. An unloaded AVM1 child

`loader_drop_content` now calls `actionUnloadAvm1ChildUnderAvm2`: the playhead stops. A frame-1 script that is already due still runs once, because
Flash traces `child` after the unload (`avm2_loads_avm1_events`). The child's own `stop()` and `play()` now work too.

No capture covers a child with several frames. The probe `unload` asks when `a` and `b` stop after `unload()`, `unloadAndStop()`, a second `load()` and
`removeChild(loader)`. In ours the frames stop at the unload, but a `setInterval` of the unloaded child keeps firing.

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
| LocalConnection | `avm2_net.c:1717` `lc_send` |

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

**Render canary:** still running when this interim version was pushed.

## 7. Expected-flip ledger

| row | trace | pixels |
|---|---|---|
| `from_shumway/avm1movie` | rm -> **pass** | - |
| `mixed_avm/avm2_loads_avm1_events` | rm -> **pass** | - |
| `mixed_avm/avm2_loads_avm1` | pass -> **fail**; pass again with the golden of section 3 | - |
| `regression/avm2_load_order` | new row, **pass** | - |

`avm2/avm1_root` stays a mismatch and gains 6 matching lines (12 to 18 of 58). No pixel change is expected.

## 8. Refuted or narrowed

- *"Resolve the LocalConnection listener at delivery for every send"* (wave 1): breaks `avm2/localconnection`. Only a send from the poll may wait.
- *"Only the frame scripts of an AVM1 child wait"* (wave 1 step 2): its init actions wait too. With step 2 they ran before `Load complete!`; the old golden hid that,
  the capture shows it.
- *"An image completes in the poll"* (wave 1 kept it): it completes one tick later.

## New unclaimed leads

1. **`_root.onEnterFrame` of an AVM1 child under an AVM2 parent never fires** in ours. The `unload` probe prints no `a tick` line.
2. **A `setInterval` of an unloaded AVM1 child keeps firing** in ours. The probe asks Flash.
3. `gotoAndPlay` / `gotoAndStop` on such a child's own root timeline is not honoured (read in the code, not graded).
4. At most 8 AVM1 children per run (`g_avm1_child_levels`), and a level is never used again after an unload. A game that loads AVM1 movies in turn runs out.

## Not done

| what | completion mechanism |
|---|---|
| `mixed_avm/avm1_loads_avm2` | the host switch (wave 1 report, section 4) |
| proof of the LocalConnection rule | capture of the `localconnection` probe; if `next` is received too, drop the poll condition in `lc_send` and let any send wait one tick |
| how long an unloaded AVM1 child runs | capture of the `unload` probe; then the stop belongs in `actionUnloadAvm1ChildUnderAvm2` |
| browser (WASM) build | not built here. No new source file; the change is plain C in files the browser build already compiles |

## LOCAL ORACLE REQUESTS

Run `w2-avm2-loaders-probes/build.sh` first (mxmlc). Trace only, direct runs, **one player at a time** (LocalConnection is shared between players).

1. `w2-avm2-loaders-probes/localconnection/test.swf` (with `data.txt` beside it), Windows and Linux, 3 runs each, about 3 s of movie.
   Ours: `same`, `next`, `exit` give `error`; `poll0` and `poll1` are received; `poll2` and `poll9` give `error`.
2. `w2-avm2-loaders-probes/unload/test.swf` (with `a.swf`, `b.swf`, `c.swf` beside it), Windows and Linux, 1 run each, about 3 s of movie.
3. `mixed_avm/avm2_loads_avm1_v9` and `_v10` on Linux again, 3 runs each, strictly one after the other. This checks the guess of section 2.
