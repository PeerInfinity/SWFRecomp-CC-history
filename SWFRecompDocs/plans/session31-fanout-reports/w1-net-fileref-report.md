# s31 w1-net-fileref: AVM1 allowNetworking, LoadVars/XML requests, FileReference downloads and postData

Slot `w1-net-fileref`, wave 1 (implementation). Base `origin/master` `f5e4b8a4`. Upstream corpus: Ruffle **`3e5914c74`**
(downloaded 2026-12-23: avm1, avm2, from_gnash, from_shumway, visual, text, fonts). Box: SETUP_STATUS all OK (apt,
Pillow, Dawn). The before leg is an untouched copy of the same checkout on the same box, with the same tests.

**NEW files**
- `SWFRecompDocs/plans/session31-fanout-reports/w1-net-fileref-report.md` (this file)
- `SWFRecompDocs/plans/session31-fanout-reports/w1-net-fileref.patch`

No new source file, fixture or canary member. `verify_output.py`, `swf.c`, `swf_core.c` and the recompiler are untouched.

## 0. Verdicts and EXPECTED-FLIP LEDGER

| item | verdict |
|---|---|
| AVM1 `allowNetworking` policy | **GO, landed.** 6 rows |
| AVM2 `NetConnection.connect` / `NetStream.play` gate and request log | **GO, landed.** 3 rows |
| AVM1 FileReference real downloads, `postData` | **GO, landed.** 3 rows |
| `avm1/file_reference_upload_request` | already passed on clean master; still passes |
| `timer_run_actions`, `loadmovie_replace_root`, `root_onload_loaded_level` | pass before and after |
| `verify_output.py` | **no change needed**: `variant_defines()` already passes `-DALLOW_NETWORKING` to AVM1 builds |

**Trace axis: 12 fail → pass, 0 losses.** Before = `output_mismatch` on all twelve, in graphics:

| row | before | after | after, no-graphics |
|---|---|---|---|
| `avm1/allow_networking` | fail | pass | pass |
| `avm1/allow_networking__internal` | fail | pass | pass |
| `avm1/allow_networking__none` | fail | pass | pass |
| `avm1/load_vars_allow_networking` | fail | pass | pass |
| `avm1/load_vars_allow_networking__internal` | fail | pass | pass |
| `avm1/load_vars_allow_networking__none` | fail | pass | pass |
| `avm1/file_reference_download_request` | fail | pass | pass |
| `avm1/file_reference_download_cancel_request` | fail | pass | pass |
| `avm1/file_reference_post_data` | fail | pass | pass |
| `avm2/allow_networking` | fail | pass | not run |
| `avm2/allow_networking__internal` | fail | pass | not run |
| `avm2/allow_networking__none` | fail | pass | not run |

**Pixel axis: no expected moves.** None of the twelve has an image comparison.

`NO_GO_REGISTER.md`'s row "FileReference `download()`/`upload()`/`postData`" can be closed for AVM1: its reopen criterion
was met and the work is done. I did not edit the register.

## 1. Mechanism

Line numbers are in `SWFModernRuntime/src/actionmodern/action.c` with the patch applied, unless a file is named.

- **Policy.** `AVM1_NAVIGATE_BLOCKED` (`internal` and `none`) and `AVM1_FETCH_BLOCKED` (`none`) are set from the
  existing `ALLOW_NETWORKING` define (:998). AVM1 never throws for it. A blocked load starts nothing and fires no callback.
- **Request log timing.** Ruffle logs a fetch when its future is first polled, after the frame's scripts. AVM1 requests
  are now queued (`avm1QueueGetFetch` :1013, `avm1QueueFormRequest` :42545) and flushed by `processLoadVarsLoads`,
  `actionProcessDeferredFailedLoads`, and the XML and Sound load callbacks. `loadMovie`, `loadMovieNum`,
  `MovieClip.loadMovie`, `loadVariables`, `loadVariablesNum`, `loadClip`, `loadSound`, `XML.load`, `NetStream.play` and
  `LoadVars.load` logged nothing before.
- **LoadVars.** `send` was a stub; it now converts url, window and method, reads the variables (even with no url),
  navigates and returns true. `sendAndLoad` converts everything before it checks the target. Load state is written in
  Flash's order (`loaded`, `_bytesLoaded`, `_bytesTotal`) and through setters (`lvResetLoadState`).
- **XML.** `load` returns true for a missing file (it reported whether the file existed), `send` returns true, and
  `sendAndLoad` logs its POST.
- **NetConnection.connect(url)** returns true for a pending remote attempt, false under `none`.
- **XMLSocket.connect** returns true for a host that can be tried, false for an unresolvable one or under `none` (§3).
- **SharedObject.** `getRemote` returns an object, or null under `none`. `getLocal` returns null under `none`: a 3-line
  early return in `avm1_amf.c` `builtin_so_getLocal`, the only line near w1-shared-objects' work.
- **FileReference.download** logs its request after `onSelect` (GET, or POST with the raw `postData`), then reads the
  bundled `<host>/<path>` file (`filerefDownloadFetch`): progress per `debug-chunk-size`, total -1 without a length,
  a broken download completes if any data arrived, and no data is an `onIOError`.
- **FileReference.postData** is an own DONT_ENUM accessor. Its text is in a side table because `actionSetMember`
  overwrites an own accessor's value slot with the raw assigned value after the setter returns.
- **AVM2** (`avm2_net.c`): `nc_connect` and `ns_play` call `avm2_networking_gate` for a non-null argument, and `ns_play`
  queues its GET.
- **Owners:** `builtin_loadvars_send` :48974, `lvCollectFormValues` :48913, `lvResetLoadState` :48899, `builtin_loadvars_sendAndLoad` :49004, `builtin_loadvars_load` :49293, `builtin_xml_load` :22624, `builtin_xml_send` :22700, `builtin_xml_sendAndLoad` :22717, `builtin_nc_connect` :4983, `builtin_xmlsocket_connect` :47368, `builtin_sharedobject_getRemote` :46828, `builtin_ns_play` :4730, `filerefDownloadResolve` :48283, `filerefDownloadFetch` :48238, `filerefPostDataSet` :47798, `filerefDefineOwnPostData` :47830.

## 2. Gate results (graphics, before and after on the same box)

- **Brief's gate, 80 rows** (every AVM1/AVM2 row whose golden has `Navigator::`, every `file_reference*` /
  `filereference*` row, variants, the 3 confirm rows): 12 fail → pass, 59 pass on both sides, 9 fail on both sides with
  identical output. **0 losses.** The 9 belong to other work: `avm2/loader_load` (header/variable order) and eight AMF rows
  (`avm1/netconnection_deserialize_amf0/{array_constructor_unavailable,constructor_probe,date_constructor_throws,date_xml_edge_cases,ecma_array_length}`,
  `avm1/netconnection_serialize_{argument_order,strict_array_xml_stringification_error,xml_node}`).
- **Related rows, 135** (gnash LoadVars, XML, XMLSocket, NetConnection, NetStream, LocalConnection, Sound, MovieClip,
  MovieClipLoader v5 to v8; avm1 load, mcl, sound, xml, socket, localconnection and decls rows; 14 `regression` rows):
  **0 status changes** (107 pass, 9 ruffle_matched, 19 fail on both sides). The 19 failures print the same diff on both sides.
- `avm2/local_connection_allow_networking` passes after.
- The `NetConnection.connect` rule was narrowed after these runs. I re-ran the rows that reach it: gnash
  `NetConnection-v5` to `-v8` with the three `__fp9` variants, `avm1/allow_networking` ×3, `netconnection_send_remote`,
  `netconnection_serialize_arrays`. No status moved; actual output of `NetConnection-v6` and `-v8` is byte-identical to before.
- No-graphics, after only: the nine AVM1 flips, `file_reference_upload_request`, `geturl`, `loadvariables_method`,
  `sound_load_props`: all pass.
- **Gnash per-player variants, 25 rows:** `MovieClip-v6`, `-v7`, `-v8` (`__fp9`, `10`, `13`, `14`, `16`, `19`, `21`) and
  `XML-v5` to `-v8` `__fp9`: 0 status changes. These, and the `NetConnection` `__fp9` rows, were run after only and compared
  with the published graphics CI results of `48f6ca59`, not with a before run on this box.

**Gate rows by name:** `avm1/allow_networking`, `avm1/allow_networking__internal`, `avm1/allow_networking__none`, `avm1/allow_networking_import_assets`, `avm1/allow_networking_import_assets__internal`, `avm1/allow_networking_import_assets__none`, `avm1/allow_networking_import_assets2`, `avm1/allow_networking_import_assets2__internal`, `avm1/allow_networking_import_assets2__none`, `avm1/amf0_array_matrix`, `avm1/amf0_serde_suite`, `avm1/amf_array_indices`, `avm1/amf_array_serialization`, `avm1/amf_serialize_typed_objects`, `avm1/amf_strict_array_serialization`, `avm1/amf_swf6_case_insensitive_typed_objects`, `avm1/amf_swf6_serialize_typed_objects`, `avm1/amf_swf8_case_sensitive_typed_objects`, `avm1/file_reference_browse_cancel`, `avm1/file_reference_download_cancel`, `avm1/file_reference_download_cancel_request`, `avm1/file_reference_download_httperror_dns_error`, `avm1/file_reference_download_httperror_status_code`, `avm1/file_reference_download_request`, `avm1/file_reference_download_success`, `avm1/file_reference_list_asbroadcaster`, `avm1/file_reference_list_browse_cancel`, `avm1/file_reference_list_browse_invalid_filters`, `avm1/file_reference_list_browse_select`, `avm1/file_reference_listeners_per_instance`, `avm1/file_reference_post_data`, `avm1/file_reference_upload_httperror_dns_error`, `avm1/file_reference_upload_httperror_status_code`, `avm1/file_reference_upload_request`, `avm1/file_reference_upload_success`, `avm1/geturl`, `avm1/geturl_opcode_target_normalize`, `avm1/geturl_target_normalize`, `avm1/load_vars_allow_networking`, `avm1/load_vars_allow_networking__internal`, `avm1/load_vars_allow_networking__none`, `avm1/loadvariables_method`, `avm1/netconnection_deserialize_amf0/array_constructor_unavailable`, `avm1/netconnection_deserialize_amf0/constructor_probe`, `avm1/netconnection_deserialize_amf0/date_constructor_throws`, `avm1/netconnection_deserialize_amf0/date_xml_edge_cases`, `avm1/netconnection_deserialize_amf0/ecma_array_length`, `avm1/netconnection_deserialize_amf0/malformed_xml`, `avm1/netconnection_deserialize_amf0/unsupported_value`, `avm1/netconnection_deserialize_strict_array_undefined`, `avm1/netconnection_send_remote`, `avm1/netconnection_serialize_argument_order`, `avm1/netconnection_serialize_arrays`, `avm1/netconnection_serialize_strict_array_xml_stringification_error`, `avm1/netconnection_serialize_top_level_primitives`, `avm1/netconnection_serialize_xml_node`, `avm1/xml_socket_connect_null`, `avm2/allow_networking`, `avm2/allow_networking__none`, `avm2/allow_networking__internal`, `avm2/amf_array_serialization`, `avm2/filereference_browse_cancel`, `avm2/filereference_browse_select`, `avm2/filereference_load`, `avm2/filereference_save`, `avm2/filereference_save_and_browse`, `avm2/filereference_save_and_load`, `avm2/filereference_uninitialized`, `avm2/filereferencelist_browse_cancel`, `avm2/filereferencelist_browse_select`, `avm2/loader_load`, `avm2/loader_method`, `avm2/navigateToURL_target_normalize`, `avm2/net_navigateToURL`, `avm2/netconnection_call_with_responder`, `avm2/netconnection_send_remote`, `avm2/netconnection_serialize_arrays`, `avm1/timer_run_actions`, `avm1/loadmovie_replace_root`, `avm1/root_onload_loaded_level`

**Render canary:** **25/25 PNGs md5-identical** over 23 members, no trace or image status change. I did not render the
full 210-member list (about an hour per leg here). A string scan of all 210 members' SWFs for the affected API names and
URL actions found 19 that could reach a changed function; those 19 were rendered plus 4 controls. The other 187 were not
rendered.

## 3. Where I had to choose between recordings

- **XMLSocket.connect.** `avm1/allow_networking` wants true for `localhost:8000` with nothing listening; gnash
  `XMLSocket-v5..v8` want false for `madeuphost`. There is no resolver, so a single-label host other than `localhost`, with
  no socket script, counts as unresolvable. This is a heuristic that fits both recordings.
- **NetConnection.connect(url).** `avm1/allow_networking` wants true for `https://example.com/`; gnash
  `NetConnection-v6..v8` (line 194) recorded false for `http://www.blacklistedserver.org`. I return true only when the URL
  has a path after the host. That is a guess at the distinction, not a known Flash rule; see the oracle request. My first
  version returned true for every URL and turned that gnash line wrong **without changing the row's status**.

Not verified against Flash: that blocked loads fire no callbacks at all (Ruffle does this for LoadVars), that
`download()`/`upload()` are allowed under `none` (upstream marks it TODO; I left them ungated), and that a later
`upload()` sends the downloaded bytes (Ruffle does; no row covers it).

## 4. Refutations

- The brief expected the AVM1 policy to need runner work. It does not; the define already reaches AVM1.
- `file_reference_upload_request` was listed as a row to flip. Clean master already passes it.
- Storing `postData` in the accessor's own value slot does not work, for the reason in §1.

## 5. Patch scope (every function touched)

- `action.c`, new: `avm1QueueGetFetch`, `avm1QueueFormRequest`, `builtin_xml_send`, `builtin_sharedobject_getRemote`,
  `filerefPostDataFind`, `filerefPostDataGet`, `filerefPostDataSet`, `filerefDefineOwnPostData`, `filerefPostDataAlloc`,
  `filerefDebugParam`, `filerefDownloadFetch`, `lvStoreState`, `lvResetLoadState`, `lvCollectFormValues`,
  `lvFreeFormValues`, `lvMethodArg`, `builtin_loadvars_send`, `lvSpawnFetch`.
- `action.c`, changed: `aq_dispatch_sound_load`, `builtin_sound_loadSound`, `builtin_lc_connect`, `builtin_lc_send`,
  `builtin_ns_play`, `builtin_nc_connect`, `aq_dispatch_xml_load`, `builtin_xml_load`, `builtin_xml_sendAndLoad`,
  `initXMLPrototype`, `actionProcessDeferredFailedLoads`, `avm1_log_form_fetch`, `avm1_log_navigate`, `actionGetURL`,
  `builtin_mcl_loadClip`, `AVM1_IMPORT_ASSETS_BLOCKED`, `initSharedObjectPrototype`, `builtin_xmlsocket_connect`,
  `FileRefState`, `filerefStateSet`, `filereflistDialogResolve`, `filerefBroadcastProgress`, `filerefDownloadResolve`,
  `builtin_fileref_upload`, `filerefDefineOwnListeners`, `builtin_loadvars_sendAndLoad`, `processLoadVarsLoads`,
  `builtin_loadvars_load`, `initLoadVarsPrototype`, `actionGetURL2`, `actionCallMethod` (the `loadMovie` and
  `loadVariables` arms).
- `avm1_amf.c`: `builtin_so_getLocal`. `avm2_net.c`: `nc_connect`, `ns_play`.

**Browser build: not linked here** (no Emscripten on this box). The patch adds no file and no new external symbol;
`swf_log_*` have stubs outside `log_fetch`, and `findDataFile` was already called from ungated code. The related rows
compile the arm without `log_fetch`. A browser build at landing would settle it.

## 6. Unfinished

- `loadMovieNum` through `actionGetURL` logs a plain GET even if the script passed a method, because that function does not
  receive the method. To finish: pass `send_vars_method` through from `actionGetURL2`. No row needs it.
- `XML.sendAndLoad` still never delivers a reply, as before; only the request is logged.
- `LoadVars.send` opens no browser page in the web build (`getURL` through GetURL2 does not either).

## 7. New unclaimed leads

- `avm2/loader_load`: `aaa=bbb&cccc=true` where the golden has `cccc=true&aaa=bbb`, a URLVariables enumeration-order issue.
- gnash `NetConnection-v6..v8` lines 196 and 197 want `NetConnection.Connect.Failed` / `error` for the refused http host.
  Ours fires nothing there. Those are the only lines `-v6` and `-v8` differ from the fp30 golden in (`-v7` not diffed).

## LOCAL ORACLE REQUESTS

1. AVM1, SWF8, Flash Player 32: trace the return value and every `onStatus` code of `NetConnection.connect(u)` for `u` =
   `http://example.com`, `http://example.com/`, `http://www.blacklistedserver.org`, `http://www.blacklistedserver.org/`,
   `rtmp://example.com/app`. Settles the path-or-host question in §3.
2. AVM1, SWF8: trace the return value of `XMLSocket.connect(h, 8000)` for `h` = `localhost`, `127.0.0.1`, `madeuphost`,
   `made.up.invalid`. Settles the resolver heuristic.
