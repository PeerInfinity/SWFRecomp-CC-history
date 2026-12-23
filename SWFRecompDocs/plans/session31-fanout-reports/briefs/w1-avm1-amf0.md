**AVM1 AMF0: one serializer/deserializer model for LocalConnection, NetConnection and SharedObject (M–L; IMPLEMENTATION in wave 1).**

You deliver a LANDABLE patch: follow the **Wave-2 additional rules** in `BRIEFS_COMMON.md` too, and deliver `w1-avm1-amf0.patch`.

About 33 of the new upstream rows fail here, all `avm1/`: `localconnection_*`, `netconnection_deserialize_amf0/*`,
`netconnection_serialize_*`, `shared_object`, `shared_object_deserialize_amf0_*`, `shared_object_serialize_*`,
`shared_object_self_ref`, `xml_stringification_error_stops_later_attribute_conversions`. Take the exact failing list from
`wave1-new-failing.txt` in the session dir (plus the drifted `avm1/netconnection_serialize_arrays`).

What the diffs show (2026-12-20 no-graphics canary; verify, these are symptoms, not owners):
1. **Date values are built through the scriptable `Date` binding**: the decoder looks up `_global.Date` (getters fire, once
   per Date), takes its `prototype`, runs the constructor afterwards with argc 0, and errors in it surface as
   `Warning: Uncaught exception, …`. Order of getter / prototype / constructor calls is pinned by `*_date_argument_order`,
   `*_date_constructor_throws`, `constructor_probe`, `date_xml_edge_cases`. We build a native Date directly.
2. **StrictArray / ECMAArray use the scriptable `Array` constructor** the same way; `array_constructor_unavailable`,
   `ecma_array_length` (0x80000000 → length −2147483648).
3. **One reference table** is shared across all LocalConnection arguments and nested values (`shared_reference_table`,
   `sibling_reference_state`, `top_level_array_references`, `xml_reference_slot_behavior`).
4. **XML serialization calls attribute `toString`** and its exception propagates out of `send` / `call` / `addHeader` /
   `flush` / `XML.toString`; later conversions do not run. XMLNode (not XML) serializes as Unsupported (0x0D).
5. SharedObject values go through the same encoder/decoder. **Many `shared_object*` rows also need harness support that does not exist yet**
   (`[shared_objects]` `.sol` preload in `test.toml`): sibling **w1-shared-objects** builds it and owns the LSO container, storage model,
   `getSize` and `verify_output.py`. You own the AMF0 VALUE core. For an SO row that needs a preload, implement the value rule, unit-check it through
   LC/NC, and mark the row "needs w1-shared-objects" in the ledger.

Read the Ruffle commits that added the tests (`core/src/avm1/flash_... amf`, `core/src/avm1/globals/{local_connection,
netconnection,shared_object}.rs`, `flash-lso`), and prior AMF0 work: `polish-sweep-arc.md` (grep AMF0). Our owner is
`SWFModernRuntime/src/actionmodern/` (grep `amf0`). **An earlier finding: the array rule is CHANNEL-scoped** (LC, NC and
SO differ); do not unify a rule the goldens split. Every currently passing `localconnection_*`, `netconnection_*`,
`shared_object*` and AVM2 AMF row is your gate; name every row and state 0 losses. The AVM2 row `avm2/amf0_date_xml_reference`
(rm, 2 lines) is a rider.
