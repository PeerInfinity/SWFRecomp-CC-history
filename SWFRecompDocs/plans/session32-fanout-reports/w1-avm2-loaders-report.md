# w1-avm2-loaders: one model of the Loader queue

Session 32, wave 1, slot `w1-avm2-loaders`. Base `origin/master` `da00181c6`; upstream Ruffle `8ac301c93`.

**New files on this branch** (all under `SWFRecompDocs/plans/session32-fanout-reports/`; no source file is changed):

- `w1-avm2-loaders-report.md` (this file)
- `w1-avm2-loaders-prototype.patch`: **step 1**, applies to `origin/master`
- `w1-avm2-loaders-step2.patch`: **step 2**, applies on top of step 1
- `w1-avm2-loaders-probes/`: probe SWFs for the local oracle requests

## 0. Verdicts

One model explains five of the six rows. Every Flash golden I checked fits it except `mixed_avm/avm2_loads_avm1_v9`
and `_v10`, whose origin is unknown (§3).

| row | before | step 1 | step 2 | verdict |
|---|---|---|---|---|
| `from_shumway/as3-loader/LoaderTest` | rm | **pass** | pass | **GO** (step 1) |
| `avm2/loader_events_2` | rm | **pass** | pass | **GO** (step 1) |
| `from_shumway/as3-loader/events/loader-events` (not in the brief) | rm | **pass** | pass | **GO** (step 1) |
| `from_shumway/avm1movie` | rm | rm | **pass** | **HOLD** on two captures (§3) |
| `mixed_avm/avm2_loads_avm1_events` | rm | rm | **pass** | **HOLD** on the same captures |
| `mixed_avm/avm1_loads_avm2` | fail | fail | fail | **HOLD**, M to L. Completion mechanism: the host switch of §4 |
| `avm2/avm1_root` | fail | fail | fail | not explained by the model (§5). No gate built |

- **Step 1 is worth +3 rm -> pass.** Gate: 132 rows in both modes, 0 losses, images unchanged. **GO, land-ready.**
- **Step 2 is worth +2 rm -> pass and costs 3 pass -> fail**: `mixed_avm/avm2_loads_avm1`, `_v9`, `_v10`.
  Do not land it before the captures of §3 exist.
- This is an AVM2 change: grade it with `categories=full`.

## 1. The model

Flash polls its I/O **once per tick, after `exitFrame` and after the exit-frame `init`/`complete` events**. The root's
own first frame runs *inside* such a poll. Everything else follows from those two sentences.

Tick T1 is the tick that runs the root's constructor.

**Which poll delivers a load()**

| load() issued | delivered by |
|---|---|
| in T1 (root constructor or frame 1) | the poll that ends T2, after T2's `enterFrame` and `exitFrame` |
| in tick n > 1, before that tick's poll (for example from `complete` in the exit-frame events) | the poll that ends tick n |
| by a handler that this poll itself runs | the poll that ends tick n+1 |

**What happens, with the delivering poll in tick n**

| step | AVM2 parent, AVM2 child | AVM2 parent, AVM1 child | AVM2 parent, image |
|---|---|---|---|
| `open`, `progress 0`, `progress n` | poll of n | poll of n | poll of n |
| child constructor, `added` (twice), `addedToStage` | tick n+1, after the `enterFrame` broadcast, before frame scripts; `stage` and `parent` are null in the constructor | `added` of the AVM1Movie: poll of n | poll of n |
| child frame 1 | tick n+1, in the frame-script walk, after the root's scripts | its tags: poll of n (bounds are measurable in `complete`). Its scripts: tick n+1, after `enterFrame` | - |
| `init`, `httpStatus`, `complete` | tick n+1, after `exitFrame` | poll of n | poll of n (kept as it was) |
| several at once | delivered in load() order; constructed and completed **newest load first** | not decided | not decided |

Two facts go with it:

- `new Loader()` takes **two** instance names, its own and its content's. Two loaders are `instance1` and `instance3`,
  and their contents are `instance2` and `instance4` (`loader-events`).
- An AVM1 child that was unloaded before its scripts ran still runs its frame-1 script once
  (`avm2_loads_avm1_events`: `child` is traced in tick 2, after the unload).

`loadBytes()` is a different path and is unchanged.

**AVM1 parent, AVM2 child** (`avm1_loads_avm2`): a load into a clip that is not the root never runs the AVM2 movie. A
load into `_root` replaces the player's movie, and the AVM2 child becomes the main movie.

**Which golden decides what**

| golden | cells |
|---|---|
| `avm2/loader_events_2` | T1 latency; construct phase; `init` after `exitFrame`; a load() from `complete` is delivered in the same tick |
| `as3-loader/events/loader-events` | poll after `exitFrame`; construction between `enterFrame` and the scripts; script order; newest-first; names |
| `as3-loader/LoaderTest` | `enterFrame` between the last `progress` and the child |
| `mixed_avm/avm2_loads_avm1_events` | the AVM1 column; a load() from inside a poll waits for the next one |
| `from_shumway/avm1movie` | `init`/`complete` before the child's script; bounds already known; no shape hit |

**Cells no golden decides**

1. load() from an `enterFrame` handler or a frame script in a tick n > 1.
2. Whether the one-tick latency is structural or is start-up time on the wall clock (the goldens run at 12 and 24 fps).
3. The child's constructor against the `frameConstructed` broadcast and against timeline children.
4. An AVM1 child's scripts against `frameConstructed` and `exitFrame`.
5. Images: the tick, and chained image loads.
6. A Loader that is not on the display list.
7. The order of a mixed batch (AVM2, AVM1, URLLoader).
8. URLLoader: its place in the poll and its T1 latency.
9. How long an unloaded AVM1 child with several frames keeps running.

## 2. Step 1 (`w1-avm2-loaders-prototype.patch`)

Runtime only: `avm2_display.c`, `avm2_main.c`. Mechanism:

- `avm2_loader_resolve_fetches`: one poll per tick, none in the root's first tick (`g_loader_root_started`).
- `loader_boot_fetched_children`: called at the start of the construct phase, newest load first.
- `loader_run_offstage_scripts`: the first script of a child whose Loader is off the stage.
- `avm2_loader_run_exit_frame`: completes fetched children newest first.
- `loader_reserve_content_name`: the second instance name.
- AVM1 children keep today's timing.

**The harness clock (a choice for the coordinator).** `num_ticks` and the `Wait`s of `input.json` count Ruffle's
ticks, and Ruffle delivers a load in the tick that issued it. With Flash's timing the same movie needs one or two
ticks more, so tests that were written against Ruffle end before the content exists, or click before it exists. The
patch therefore extends the run and holds injected input for each tick that ends with a load on its way (capped at
`AVM2_MAX_LOAD_CHAIN`, 16). Without this, these rows fail on their budget alone: `large_preload_from_url`,
`loader_bitmap_transparency`, `loader_child_getdefinition`, `loader_duplicate_coerce`,
`loader_duplicate_coerce_new_domain`, `loader_events`, `loader_image`, `loader_reuse`, `sandbox_type_remote`,
`loader_noninteractive_try_click_root`, `loader_try_click_root`, `loader_visibility_interactive`,
`mouse_pick_avm1_root`. The alternative is a `num_ticks` entry in `flash_fixes` for each of them, but that does not
fix the `Wait`s.

## 3. Step 2 (`w1-avm2-loaders-step2.patch`) and the three goldens against it

Adds the AVM1 column: frame 1's tags are placed at the poll and its scripts wait (`AVM1U2_PLACE` / `AVM1U2_SCRIPTS` in
`avm1UnderAvm2RunFrame`, `g_aq_hold_scripts` in `action_queue.c`), `init`/`complete` fire in the poll, the child's
root converts to `_root`, an AVM1Movie has bounds and no shape hit, and `_target` of `_root/clip` reads `/clip`.

| row lost | why | what is known |
|---|---|---|
| `mixed_avm/avm2_loads_avm1` | golden has `hello from avm1!` before `Load complete!`; we now print it after | upstream's own `test.toml` says "In FP, the \"hello from avm1!\" log appears after \"Load complete\"". So upstream agrees with the model and the golden is Ruffle's order. **`flash_fixes` and RvF candidate, once captured** |
| `mixed_avm/avm2_loads_avm1_v9`, `_v10` | the parent `send()`s on a LocalConnection from `complete`; the child `connect()`s in its frame-1 script. With the script after `complete` there is no listener at send time, so the message fails | golden's origin not known. If Flash really prints line 8, the model's AVM1 column is wrong or incomplete |

I tried resolving the LocalConnection listener at delivery instead. It repairs `_v9` and `_v10` but breaks
`avm2/localconnection`, whose section "Sender calls test() on 'channel'... before the listener connects" expects
`level: "error"`. Refuted and reverted.

## 4. `avm1_loads_avm2`: HOLD

Not prototyped. Completion mechanism, the **host switch**: build `src/avm2` when any bundled child has ABC (the
`is_avm2` gate in `verify_output.py` looks at the main movie only), and when an AVM1 movie loads an entry with
`avm2_tables` into `_level0`, stop the AVM1 host and boot that child as the main movie through the `runSWF_avm2` path.
Price: M to L for one row (4 lines).

## 5. `avm1_root`: the model does not explain it

The model explains only that the child's frame 1 and the later loadMovie children run in different ticks. It does not
explain why `_level0` changes from undefined to defined, and most of the differing lines need AVM2 objects to be seen
as AVM1 clips (`_level0.as3Loader`). The row stays a mismatch and the register's "do not build a third gate" stands.

## 6. Refutations of earlier verdicts

- s22 `w1-crossvm` §4.1, "NO-GO, the ceiling is ruffle_matched" for `avm2_loads_avm1_events`: both rows it names reach
  **pass**. Its two reasons fail: re-timing the Loader rows costs only tick budget, and Flash's line 14 (`child` from
  the unloaded child) does come out, because the script is already due when the unload happens.
- s22 `w1-crossvm` §4.2 and register §1a, `loader-events` as platform-soft: the row passes, names included, without
  Ruffle's root `httpStatus`. The register row can be retired when step 1 lands.
- `RUFFLE_VS_FLASH_DIFFERENCES.md` says the ceiling of `avm1_root` is ruffle_matched. That entry is not touched here.

## 7. Checks

"Before" is the committed CI result of each suite (graphics), which was graded on this same source. "After" was run here.

| patch | mode | rows | moved |
|---|---|---|---|
| step 1 | no-graphics | 132 | `LoaderTest`, `loader_events_2`, `loader-events` rm -> pass; nothing else |
| step 1 | graphics | 132 | the same three; nothing else |
| step 1 | graphics, `--images` | 7 | none: every row with an image comparison has the same verdict and outlier count (`loader_events` 196 and `loader_loadbytes_events` 16 outliers fail before and after) |
| step 1 + 2 | no-graphics | 65 | also `avm1movie`, `avm2_loads_avm1_events` rm -> pass; `avm2_loads_avm1`, `_v9`, `_v10` pass -> fail |
| step 1 + 2 | graphics | 7 | `loader_events_2` and the same five moves |

The 132 rows are the brief's gate (70 avm2, 16 from_shumway, 12 mixed_avm, 3 import_assets, 31 regression), including
the other avm2 rows that use a Loader. Failing before and after step 1: `avm1_root`, `loader_load`, `avm1_loads_avm2`.
Step 2 was run on the 65 rows that load an AVM1 movie or have one in their name, not on all 132.

Not checked: the browser (wasm) build, and any suite outside the gate.

## New unclaimed leads

- **An unloaded AVM1 child runs for ever.** `loader_drop_content` never unloads the AVM1 level, so a child with several
  frames keeps ticking behind the parent. S, needs cell 9.
- **AVM1 parent, AVM2 child** (§4). M to L.
- `avm2_loads_avm1` golden (§3): `flash_fixes` candidate, blocked on its capture.

## LOCAL ORACLE REQUESTS

The first three decide step 2; the fps set decides whether the model holds at other frame rates.

- FLASH: `mixed_avm/avm2_loads_avm1`, trace, 10 frames, direct. Is `hello from avm1!` after `Load complete!`?
- FLASH: `mixed_avm/avm2_loads_avm1_v9`, trace, 10 frames, direct. Is `(inner swf) x set, new value: 99` printed at all?
- FLASH: `mixed_avm/avm2_loads_avm1_v10`, trace, 10 frames, direct. The same question.
- FLASH: `w1-avm2-loaders-probes/fps/avm2_2`, `avm2_12`, `avm2_60`, `avm2_120`, trace, 10 frames, direct. These are
  `loader_events_2` with another frame rate in the header. Compare where `open` falls among the `frame N` lines with
  the golden (after `frame 1`). A different place at 60 or 120 means that the latency is wall-clock time.
- FLASH: `w1-avm2-loaders-probes/fps/avm1_2`, `avm1_12`, `avm1_60`, `avm1_120`, trace, 10 frames, direct. The same for
  `avm2_loads_avm1_events`; compare also the place of `child`.
- FLASH: `w1-avm2-loaders-probes/order`, trace, 30 frames, direct. Build it first with its `build.sh` (needs mxmlc;
  **`LoadOrder.as` has not been compiled**, there is no mxmlc in the cloud). Each line is `<tick> <what>`; it covers
  cells 1 and 3 to 8.
