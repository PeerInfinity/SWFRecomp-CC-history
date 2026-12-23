# w1-shared-objects: `[shared_objects]` in the harness, `.sol` files, named subtests

**New files:** `SWFModernRuntime/include/amf_lso.h` (declarations only; the code is in the existing
`src/amf_packet.c`, so no build list changes). Plus this report and `w1-shared-objects.patch`.
No new fixtures. Base: `origin/master` `f5e4b8a4`. Upstream Ruffle: `3e5914c74b8000224216487897ad394362b99487`.

## Verdict

**GO: land.** 7 failing rows pass, and 10 new variant rows appear, all passing. No regressions in the 286 rows run.

| Item | Result |
|---|---|
| `load` | GO. The `.sol` is in the player's storage before the run; AVM1 reads AMF0, AVM2 reads AMF3 and AMF0. |
| `expected` | GO, **report-only**: it never changes a row's status (see below). |
| Named subtests | GO. 10 new rows; no existing row is renamed or regraded. |
| `getSize` / `size` | GO, both VMs. Every size in the goldens is met (279, 299, 330, and 0 for empty). |
| `shared_object_localhost_network` | GO. The cause was the loader, not SharedObject. |
| 3 `..._xml_*stringification_error*` rows, and `xml_stringification_error_stops_later_attribute_conversions` | Unchanged, still failing: **needs w1-avm1-amf0**. |

## EXPECTED-FLIP LEDGER

Trace, existing rows (all measured locally, `--mode=graphics`, same box):

| Row | Before | After |
|---|---|---|
| `avm1/shared_object` | output_mismatch | pass |
| `avm1/shared_object_deserialize_amf0_date_reference_limit` | output_mismatch | pass |
| `avm1/shared_object_deserialize_amf0_hidden_date_binding` | output_mismatch | pass |
| `avm1/shared_object_deserialize_amf0_strict_array_date_fallback` | output_mismatch | pass |
| `avm1/shared_object_localhost_network` | output_mismatch | pass |
| `avm1/system_capabilities_player_type` | output_mismatch | pass |
| `avm2/shared_object` | output_mismatch | pass |

Trace, new rows (denominator +10, all pass):

- `avm1/shared_object__reload`
- `avm1/shared_object_self_ref__reload`
- `avm1/shared_object_serialize_xml_node_unsupported__reload`
- `avm1/shared_object_deserialize_amf0_date_constructor_fallbacks__reload`
- `avm1/shared_object_deserialize_amf0_date_lookup_without_date__reload`
- `avm1/shared_object_deserialize_amf0_native_date_constructor_declines__reload`
- `avm1/shared_object_deserialize_amf0_native_date_without_constructor__reload`
- `avm1/shared_object_deserialize_amf0_strict_array_date_detection__reload`
- `avm1/system_capabilities_player_type__air`
- `avm2/shared_object__reload`

`avm1/sandbox_type_remote` stays failing but gets one line closer (2 of 3 lines printed, was 1): its network children
now load. See the leads.

Pixels: no flips expected. No render code is touched.

Not moved here, **needs w1-avm1-amf0**: `avm1/shared_object_serialize_amf0_xml_stringification_error`,
`..._xml_array_stringification_error`, `..._xml_stringification_error_persists`, and
`avm1/xml_stringification_error_stops_later_attribute_conversions`. Completion: the XML attribute `toString`
exception has to come out of the AMF0 writer. `flush` already serializes on every call after this patch, so an
exception raised there reaches the script with no further SharedObject change, provided the file is still written
first (Ruffle defers the error until the value is complete).

## Canonical variants

The bare row grades the first subtest in `test.toml`, exactly as before: `initialize` for the shared-object tests,
`flash` for `system_capabilities_player_type`. `reload` and `air` are the new rows. A set qualifies when it is not a
networking or version set, has two or more subtests, each with an `output_path`, and any has `shared_objects` or a
`player_options.runtime`. That selects exactly these 10 tests. Documented in `SWFRecompDocs/plans/variant-grading.md`.

Mapping check over avm1, avm2, from_gnash, from_shumway and regression: 3,387 rows before, 3,397 after. For all 3,387
old rows the test dir, variant, expected file and `-D` flags are identical, including the 154 existing `__variant` rows.

## How a mismatching `.sol` appears

A row with `expected` gets a `shared_objects` field in the results JSON, for example
`{"localhost//RuffleTest": {"status": "match"}}`. Statuses: `match`, `ruffle_match`, `mismatch` (sizes and first
differing offset), `missing`, `no_fixture`. **It does not change the row's status**, because no summary, diff or
comparison script has a status for "trace right, file wrong". `--verbose` prints it too.

`.sol` results after the patch: every AVM1 file compared matches Flash byte for byte, except these. They are not
status changes.

| Row | File | Why |
|---|---|---|
| `avm1/shared_object_serialize_xml_node_unsupported` | mismatch, 291 bytes, want 62 | XMLNode encoding; needs w1-avm1-amf0 |
| `avm1/shared_object_serialize_amf0_xml_stringification_error_persists` | mismatch, 119 bytes, want 132 | same rows as above; needs w1-avm1-amf0 |
| `avm2/shared_object`, `RuffleTestNonDeterministic` | mismatch, 330 bytes, want 330 | property order; Flash's own order varies, so only Ruffle's file ships |

`avm2/shared_object`'s other file, `RuffleTest`, matches.

## Mechanism

- **Harness** (`ruffle-tests/verify_output.py`): `graded_variants`, `_subtest_runtime`, `variant_defines`,
  `row_shared_objects`, `so_store_filename`, `prepare_so_store`, `check_so_store`, and two small blocks in the main
  loop. A directory per run is passed as `SWF_SO_STORE_DIR`.
- **Container and store** (`SWFModernRuntime/src/amf_packet.c`, end of file): `amf_lso_build`, `amf_lso_parse`,
  `amf_lso_file_size`, `amf_so_full_key` (moved out of `avm2_amf.c`), `amf_so_store_*`. Without the variable, and in
  every browser build, the store is inert. The browser hook (`Module.swfSharedObjectHost`) keeps its code path and
  its key spelling.
- **AVM1** (`src/actionmodern/avm1_amf.c`): `builtin_so_getLocal`, `_flush`, `_getSize`, `_clear`, new
  `so_read_file_into`, `so_scan_value`, `so_scan_pairs`, `so_key_of`. The key now comes from the calling movie's URL
  and follows Flash's rules (it was a plain name before).
- **AVM2** (`src/avm2/avm2_amf.c`): `so_full_key`, `so_get_or_create_hooked`, `so_get_size`, `so_flush`, `so_clear`,
  new `so_write_lso_body`, `so_read_lso_into`, `so_store_flush`, `so_key_of`.
- **`shared_object_localhost_network` printed nothing** because its root calls
  `loadMovieNum("http://localhost:8000/host.swf")` and the child is registered as `localhost/host.swf`; the lookup
  compared the full URL and failed, so the child never ran. `action.c` `findMovieEntryForUrl` maps an http(s) URL to
  `<host>/<path>`, and `constructLoadedURL` keeps the http URL as the child's `_url`, which is what makes the storage
  key `#localhost//so`.
- **Capabilities** (`action.c`): `playerType` is `Desktop` under AIR; `serverString` was empty and is now filled.
- **A Date in the file** (`action.c` `avm1SoDatePolicy`): one ordinary read of `_global.Date`, only when the file holds
  a Date. A script-defined `Date` makes `getLocal` return undefined; a missing or other one makes each Date undefined.

### Edits inside w1-avm1-amf0's code (merge notes)

All in `avm1_amf.c`, all needed for the file format:

- `avm1AmfWriteLsoBody`: rewritten. One reference table for the whole body, slot 0 is `data`, and the byte after each
  property is `00` (it was `09`).
- `w0_object`, XML arm: XML takes no reference slot in an LSO (one condition; Ruffle `amf/serialization.rs`).
- `Amf0Rd`: two trailing fields, `so_refs` and `so_no_date`, both 0 for the other transports. Used in `rd_ref_claim`
  and in the Date and XML arms of `rd0_value`.
- `rd0_pairs_into_object`, `rd0_pairs_into_array`: the 4,096-pair limit is gone; `date_reference_limit` has 65,535.
  Filling that array was quadratic (19 s, against the 30 s limit), so `object.c` gains `setNewArrayElement`, which
  skips the duplicate-key search for an index known to be new. The row now runs in 0.5 s. Script assignment is unchanged.

## Gate, canary, checks

- **Gate and headline, 47 rows, final code, same box, `--mode=graphics`:** every `shared_object*`, `sharedobject*` and
  AVM1 `amf*` row in avm1, avm2, from_shumway and regression, plus the 10 new rows. Against clean `origin/master`: the 7
  flips above, no other change. Still failing are the 4 w1-avm1-amf0 rows; `from_shumway/flash_net_SharedObject` stays
  `ruffle_matched` (1 line, as before).
- **AVM2 `amf*`, 13 rows, final code:** same status and counts as the published canary `5886f19c6`.
- **Neighbours, 226 rows, `--mode=graphics`:** all 12 `allow_networking` variant rows and their bare rows, a random 14 of
  the 142 gnash version rows, and every AVM1 row whose name involves loading, levels, URLs, sandbox, capabilities,
  NetConnection or LocalConnection. 223 have the same status as the published canary `5886f19c6`. The other 3
  (`avm1/load_vars_allow_networking` and its 2 variants) are newer than that run; they fail with the same counts on
  clean `origin/master`. The other 128 version rows were checked by mapping only, not run.
- **Render canary, a subset:** 21 of the 210 listed tests, 44 comparisons, **44 identical**, no status change. The subset is
  the AVM1 members plus the AVM2 loader ones, because no render file is touched. The full list was not run.
- **After those two legs** the array fill (`setNewArrayElement`) and one comment changed. The 47 gate rows were re-run on
  the final code; the 226 neighbours and the canary were not.
- **AddressSanitizer** (no-graphics, 7 shared-object rows, before the array change): no memory errors. Six end with
  LeakSanitizer's exit-time report, whose first entry is in existing string code; the reports were not compared with
  `origin/master`. `date_reference_limit` timed out, which is what exposed the slow array fill.
- **No-graphics:** no no-graphics-only code is touched. `amf_array_indices` passes on the final code.
- **Browser build:** not built (no emsdk here). The browser-only branches of `amf_packet.c` and `avm2_amf.c` pass a
  syntax check against a stub `emscripten.h`.

## Refuted or corrected premises

- The three `shared_object_deserialize_amf0_*` rows were missing fixtures, as the brief says, but the fixture alone
  was not enough: they also needed the Date rule and the 4,096-pair limit removed.
- `shared_object_self_ref` already passed: its bare row grades `initialize`. The behaviour gap was only visible in
  `__reload`.

## New unclaimed leads

- `avm1/shared_object_serialize_xml_node_unsupported` passes on trace but writes the wrong file: 291 bytes against
  Flash's 62. Flash writes an `XMLNode` as AMF0 `0x0D` (Unsupported); we write a plain object. Needs w1-avm1-amf0
  (`w0_object`; Ruffle `amf/serialization.rs` also gives `undefined` for LocalConnection).
- `get_runtime_is_air` matches `runtime = "AIR"` anywhere in `test.toml`, including one subtest's own table
  (`visual/edittext/edittext_selection_color`), and applies it to the whole test. Left alone.
- `avm1/sandbox_type_remote`: the network children now load, but `System.security.sandboxType` is one fixed string for
  the whole run (`action.c`, the `sandboxType` property). It should be `remote` for a movie loaded over http
  (Ruffle `system_security.rs` `get_sandbox_type` asks the calling clip's movie). Making it a getter should flip the row.
- AVM2 `Capabilities.playerType` stays `StandAlone` in an AIR build (`avm2_globals.c` `register_capabilities`).

## LOCAL ORACLE REQUESTS

- `System.capabilities.serverString` in full on Flash Player 32 (any AVM1 SWF tracing it, one frame). The corpus pins
  only its `PT=` entry; the other fields and their order here are **unverified**.
