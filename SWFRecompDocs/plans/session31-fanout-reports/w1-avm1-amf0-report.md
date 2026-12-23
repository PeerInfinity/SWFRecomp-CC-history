# w1-avm1-amf0: one AVM1 AMF0 codec for LocalConnection, NetConnection and SharedObject

**New files:** none in the source tree (this report and `w1-avm1-amf0.patch` only). No new `.c`/`.h`, no new fixture, no build-list change.

The branch is merged with `origin/master` at `12953aa2`, which already holds w1-shared-objects; the patch is the diff against that commit. "Before" is clean
`12953aa2` unless a line says otherwise. Upstream Ruffle read at `3e5914c74`.
"LC" is LocalConnection, "NC" NetConnection, "SO" SharedObject.

## Verdict: GO

28 rows go to pass (27 `avm1/`, 1 `avm2/`) with **0 losses** over the rows run on the same box. Every flip was checked in graphics and no-graphics builds, with
identical results. Two more `.sol` files now match Flash byte for byte (`shared_object_serialize_xml_node_unsupported`,
`shared_object_serialize_amf0_xml_stringification_error_persists`); that comparison is report-only, so it moves no row.

## Expected-flip ledger

Trace, all `avm1/` unless written otherwise. No pixel flips are expected.

| row | before | after |
|---|---|---|
| `localconnection_deserialize_amf0_constructor_probe` | fail 7/57 | pass 57/57 |
| `localconnection_deserialize_amf0_date_argument_order` | fail 3/30 | pass 30/30 |
| `localconnection_deserialize_amf0_date_constructor_throwing_callback` | fail 7/8 | pass 8/8 |
| `localconnection_deserialize_amf0_date_constructor_throws` | fail 3/12 | pass 12/12 |
| `localconnection_deserialize_amf0_date_mutating_global_getter` | fail 2/10 | pass 10/10 |
| `localconnection_deserialize_amf0_date_native_constructor` | fail 4/7 | pass 7/7 |
| `localconnection_deserialize_date_invalid_binding` | fail 2/14 | pass 14/14 |
| `localconnection_serialize_deep_prototype_error` | fail 4/6 | pass 6/6 |
| `localconnection_serialize_strict_array_xml_stringification_error` | fail 9/26 | pass 26/26 |
| `localconnection_serialize_top_level_array_references` | fail 8/10 | pass 10/10 |
| `localconnection_serialize_xml_node` | fail 2/6 | pass 6/6 |
| `localconnection_serialize_xml_node_array` | fail 12/13 | pass 13/13 |
| `localconnection_shared_reference_table` | fail 9/15 | pass 15/15 |
| `localconnection_sibling_reference_state` | fail 4/6 | pass 6/6 |
| `localconnection_xml_reference_slot_behavior` | fail 34/43 | pass 43/43 |
| `netconnection_deserialize_amf0/array_constructor_unavailable` | fail 20/22 | pass 22/22 |
| `netconnection_deserialize_amf0/constructor_probe` | fail 13/63 | pass 63/63 |
| `netconnection_deserialize_amf0/date_constructor_throws` | fail 9/49 | pass 49/49 |
| `netconnection_deserialize_amf0/date_xml_edge_cases` | fail 27/62 | pass 62/62 |
| `netconnection_deserialize_amf0/ecma_array_length` | fail 8/10 | pass 10/10 |
| `netconnection_serialize_argument_order` | fail 2/14 | pass 14/14 |
| `netconnection_serialize_strict_array_xml_stringification_error` | fail 8/12 | pass 12/12 |
| `netconnection_serialize_xml_node` | fail 7/8 | pass 8/8 |
| `shared_object_serialize_amf0_xml_array_stringification_error` | fail 4/6 | pass 6/6 |
| `shared_object_serialize_amf0_xml_stringification_error` | fail 4/6 | pass 6/6 |
| `shared_object_serialize_amf0_xml_stringification_error_persists` | fail 3/5 | pass 5/5 |
| `xml_stringification_error_stops_later_attribute_conversions` | fail 9/13 | pass 13/13 |
| `avm2/amf0_date_xml_reference` | ruffle_matched 11/13 | pass 13/13 |

The other five rows in the brief's list (`shared_object`, `shared_object_localhost_network`, `shared_object_deserialize_amf0_date_reference_limit`,
`_hidden_date_binding`, `_strict_array_date_fallback`) were fixed by w1-shared-objects and already pass on `12953aa2`. They still pass through this codec, so
they are gate rows. `shared_object_self_ref` and the drifted `netconnection_serialize_arrays` passed before the session.

## Gate results

`--mode=graphics`, same box. **0 losses.** All 205 rows below were run on the merged tree: 197 pass, 8 fail or are rm as they did before. The "before" leg
was run on `12953aa2` for the flips, every `shared_object*` row and every non-passing row but one, and on the original base `f5e4b8a4` for the rest.

- **avm1 AMF / LC / NC / SO rows passing before, all still pass (46):** `amf0_array_matrix`, `amf0_serde_suite`, `amf0_utf8_probe`, `amf_array_indices`, `amf_array_serialization`, `amf_serialize_typed_objects`, `amf_sharedobject_strict_array_serialization`, `amf_strict_array_serialization`, `amf_swf6_case_insensitive_typed_objects`, `amf_swf6_serialize_typed_objects`, `amf_swf8_case_sensitive_typed_objects`, `array_truncation_non_canonical_keys`, `localconnection`, `localconnection_array_constructor_failure`, `localconnection_array_constructor_null`, `localconnection_array_constructor_throws`, `localconnection_properties`, `localconnection_reference_identity`, `localconnection_serialize_function_array_elements`, `localconnection_serialize_inherited_array_indices`, `localconnection_serialize_inherited_throwing_getter`, `localconnection_serialize_sparse_array_getters`, `localconnection_serialize_undefined_array_elements`, `localconnection_top_level`, `localconnection_xml`, `localconnection_xml_reference_receive_cache`, `localconnection_xml_unavailable`, `netconnection_close`, `netconnection_deserialize_amf0/malformed_xml`, `netconnection_deserialize_amf0/unsupported_value`, `netconnection_deserialize_strict_array_undefined`, `netconnection_send_remote`, `netconnection_serialize_arrays`, `netconnection_serialize_top_level_primitives`, `shared_object_deserialize_amf0_date_constructor_fallbacks`, `shared_object_deserialize_amf0_date_lookup_without_date`, `shared_object_deserialize_amf0_native_date_constructor_declines`, `shared_object_deserialize_amf0_native_date_without_constructor`, `shared_object_deserialize_amf0_strict_array_date_detection`, `shared_object_members_swf5`, `shared_object_secure`, `shared_object_self_ref`, `shared_object_serialize_amf0_xml_attribute_throw`, `shared_object_serialize_typed_objects`, `shared_object_serialize_xml_node_unsupported`, `xml_stringify_utf16`
- **AVM2 AMF rows passing before, all still pass (27):** `amf_array_serialization`, `amf_custom_obj`, `amf_dictionary`, `amf_function`, `amf_invalid_date`, `amf_missing_prop`, `amf_nondynamic_function_prop`, `amf_sealed_class_dynamic_properties`, `amf_setter_error`, `amf_vector`, `amf_xml`, `amf_xmllist`, `bytearray_amf3_shared_references`, `bytearray_readobject_amf0`, `bytearray_readobject_amf3`, `bytearray_writeobject`, `local_connection_allow_networking`, `localconnection`, `localconnection_send`, `netconnection_call_with_responder`, `netconnection_close`, `netconnection_properties`, `netconnection_send_remote`, `netconnection_serialize_arrays`, `number_autoconv_amf`, `shared_object_get_local_error`, `shared_object_no_root`. `avm2/shared_object` passes too (fixed on master).
- **The five rows fixed on master, all still pass:** `shared_object`, `shared_object_localhost_network`,
  `shared_object_deserialize_amf0_{date_reference_limit,hidden_date_binding,strict_array_date_fallback}`.
- **The nine `__reload` variant rows, all pass before and after, every reported `.sol` comparison matching:** `avm1/shared_object`, `shared_object_self_ref`,
  `shared_object_serialize_xml_node_unsupported`, `shared_object_deserialize_amf0_{date_constructor_fallbacks,date_lookup_without_date,native_date_constructor_declines,native_date_without_constructor,strict_array_date_detection}`, and `avm2/shared_object`.
- **Neighbours passing before, all still pass (68; XML, Date, try/throw, MovieClipLoader, recursion):** `array_constructor`, `external_interface_escapexml`, `external_interface_toxml_array`, `external_interface_toxml_basic`, `external_interface_unescapexml`, `loadvars_tostring`, `mcl_as_broadcaster`, `mcl_events_swf_version`, `mcl_getprogress`, `mcl_loadclip`, `mcl_loadclip_properties`, `mcl_loadclip_replace_root`, `mcl_mislabeled_target`, `mcl_replace_root_swf7_to_swf5`, `mcl_replace_root_swf7_to_swf6`, `mcl_target_gif87a`, `mcl_target_gif89a`, `mcl_target_jpg`, `mcl_target_png`, `mcl_unloadclip`, `movieclip_onconstruct`, `try_catch_finally`, `try_catch_stack`, `try_finally_simple`, `virtual_property_recursion_double_swf6`, `virtual_property_recursion_double_swf7`, `virtual_property_recursion_scope`, `virtual_property_recursion_swf6`, `virtual_property_recursion_swf7`, `watch_recursion_double_swf6`, `watch_recursion_double_swf7`, `watch_recursion_swf6`, `watch_recursion_swf7`, `xml`, `xml_append_child`, `xml_append_child_with_parent`, `xml_attributes_read`, `xml_cdata`, `xml_child_nodes_edge_cases`, `xml_clone_expandos`, `xml_constructor_stored_ignore_white`, `xml_first_last_child`, `xml_getbytes`, `xml_has_child_nodes`, `xml_idmap`, `xml_ignore_comments`, `xml_ignore_white`, `xml_insert_before`, `xml_inspect_createmethods`, `xml_inspect_doctype`, `xml_inspect_parsexml`, `xml_inspect_xmldecl`, `xml_load`, `xml_namespaces`, `xml_parent_and_child`, `xml_remove_node`, `xml_reparenting`, `xml_siblings`, `xml_socket`, `xml_socket_close_in_handler`, `xml_socket_connect_null`, `xml_socket_on_data`, `xml_socket_segmented`, `xml_status_mismatched_tags`, `xml_to_string`, `xml_to_string_comment`, `xml_unescaping`, `xmlnode_proto`.
  Failing before and after with the same line counts: `date` 6289/6335, `globals_monkeypatch` 49/306, `xml_loaded` 50/78, `xml_prototype_lazy` 5/8.
- **`regression/` (7 pass):** `avm1_xml_first_action_proto`, `avm1_xmlnode_first_action_proto`, `avm2_localconnection_domain`, `avm2_sharedobject_flushstatus`, `lc_method_type1_args`, `lc_onstatus_type1_args`, `xml_onload_type1_args`
- **`from_gnash/actionscript.all/`:** `XML-v6`, `XML-v7`, `XMLNode-v5`, `XMLNode-v6`, `XMLNode-v8` pass; `XML-v5` 440/449 and `XML-v8` stay rm. Unchanged.
- **`mixed_avm/` (cross-VM LocalConnection), all 12 rows unchanged:** 10 pass; `avm1_loads_avm2` fails and `avm2_loads_avm1_events` is rm, before and after.

**Render canary:** on the original base, 205 tests, 270 comparisons, **270 identical**, 0 differ, no trace or image status change. 23 of the tests ran before their suites had been
downloaded, so they were captured again as a separate before/after pair (45 comparisons, 45 identical). No covering member was added: the change has no pixel
class of its own, and its trace behaviour is covered by the upstream rows above.
On the merged tree only the `avm1/` members were repeated: 14 tests, 32 comparisons, 32 identical.

## What was wrong, and the rule now

Everything is in `SWFModernRuntime/src/actionmodern/`. The goldens are treated as Flash: the pre-launch Flash Player 32 run matched most of them exactly, and the rest need a localhost fetch or a `.sol` preload.

**Reference table** (`avm1_amf.c`: `w0_ref_or_claim`, `rd_ref_claim`, `rd_reference`). It was per value, capped at 256 entries.

| channel | scope | XML documents |
|---|---|---|
| LC | one table over all arguments, written and read **last to first** | take a wire index; markup is generated before the lookup, so attribute `toString` runs on every occurrence |
| NC | a fresh table per argument / header / response | take an index, read back as the same object |
| SO | one table over the body; slot 0 is `data` | no index, always written in full |

On an LC read a wire index is not the same thing as a position in the value table. XML uses up an index without entering the table, and a reference to a
Date builds *another* Date. `localconnection_xml_reference_slot_behavior`, `_sibling_reference_state` and `_shared_reference_table` need all of it. The old
"hide references between siblings" rule was an approximation of this and is gone.

**Dates** (`rd_date`; `action.c`: `avm1AmfDateBinding`, `avm1AmfRunDeferredDate`). LC and NC look up `_global.Date` once per Date, run its getter, and:
- getter throws: reported as `Warning: Uncaught exception, …`, value undefined;
- not a function: undefined;
- native Date: a real Date. Another native constructor: its own `new` result;
- script function: an object on that function's prototype. The constructor runs with no arguments *after* the callback, newest Date first, stopping at the
  first error, and not at all if the callback threw.

SO resolves the binding once, with an ordinary read, and only if the file contains a Date. A script function there makes `getLocal` return undefined.

**Arrays** (`avm1AmfInitArrayProto`). Strict and ECMA arrays both take the prototype of the current `Array` binding, read as data; no script runs. The ECMA
length is a signed 32-bit floor (`ecma_array_length`). The strict/ECMA choice stays per channel, as the goldens split it (`w0_array_view`).

**XML** (`xml_attr_value`, `avm1AmfXmlMarkup`). Attribute values of any type are converted while serializing. After the first error no more script runs. LC, NC and
SO still queue or store the finished bytes and then throw; `XML.toString` throws without a result. A bare XMLNode writes undefined on LC, 0x0D on NC and SO.

**Containment.** A throw from an LC receiver, `onStatus` or an NC responder is reported and the remaining messages are still delivered.

**Player lifetime** (`actionHasPendingLoadInits`). The tick loops could exit with an LC message still queued. `localconnection_deserialize_date_invalid_binding`
sends its second message from the first one's callback. The condition sits inside the existing predicate, so w1-exec-order's `swf.c` / `swf_core.c` are not touched.

**Limits removed:** 256-byte names, 4096 pairs per object, 512 entries per array view, 100 prototype links (`_deep_prototype_error` needs 255).

Two smaller fixes came with it. `var A = Array; new A(2)` now builds a real array (`pushNamedConstruct`); it used to give a plain object with no `length`.
`XML.sendAndLoad`, which master now logs with its body, throws an attribute error and sends no request, as Ruffle does.

**AVM2 rider** (`avm2_amf.c`): the reference indexes were already right. The two wrong lines were the error for an out-of-range index, now RangeError 2006.

## SharedObject: what was replaced on master

w1-shared-objects landed first and brought its own `.sol` value reader. Kept as they are: the container, the store, storage keys, `getSize` and
`verify_output.py`. Replaced, so that there is one codec:

- `so_scan_value`, `so_scan_pairs` and `so_read_file_into` (`avm1_amf.c`) by `skip_value` and `avm1AmfReadLsoBody`;
- `avm1SoDatePolicy` (`action.c`) by `avm1AmfDateBinding`. One rule differs: a native constructor other than Date is now constructed, where it gave undefined.
  Ruffle's `deserialize_lso` constructs it; both versions pass the corpus rows;
- `builtin_so_flush` now stores the file first and then throws an XML attribute error.

Before that merge I checked the value rules against the 16 tests' `.sol` files with a throwaway hook: every load printed its golden and all 15 bodies written
were byte-identical to Flash's. Master's harness now confirms this on its own: every fixture compared in the gate reports `match`, except
`avm2/shared_object`'s `RuffleTestNonDeterministic.sol`, which mismatches in the same way before and after (AVM2, not touched here).

## Refutations of the brief

- "XMLNode serializes as 0x0D": true on NC and SO, but LC writes undefined (`localconnection_serialize_xml_node`).
- "StrictArray / ECMAArray use the scriptable `Array` constructor the same way": the constructor and accessors never run; only the stored prototype is used.
- Rider "Date and XMLDocument need a reference index": they already had one; only the error type was wrong.
- `shared_object` and `shared_object_localhost_network` were not AMF0 rows (`getSize`, storage path).

## Not verified

- No CI run: grading is the coordinator's. `avm2_amf.c` changed, so the grading run should use `categories=full`.
- Local runs exceeded the `-P 2` cap for the first part of the session (up to five jobs). No timeouts resulted. All
  the "after" results in the ledger and gate, and the "after" canary, come from runs made at `-P 2`; the `.sol` checks and part of the "before" canary do not.
- Remaining limits: values nested deeper than 256 levels are cut off (it was 48), and a strict array over 65,536 elements is written as ECMA (unchanged).

## New unclaimed leads

- `flash.xml.XMLDocument` read from AMF0 in AVM2 comes back as a String (`avm2_amf.c`, `M0_XML` in `rd0_value`). No corpus row grades the type.

## LOCAL ORACLE REQUESTS

none
