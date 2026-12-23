**SharedObject tests: harness support for `[shared_objects]` in `test.toml`, the LSO file reader/writer, and named subtests (M; IMPLEMENTATION in wave 1).**

You deliver a LANDABLE patch: follow the **Wave-2 additional rules** in `BRIEFS_COMMON.md` too; deliver `w1-shared-objects.patch`.

Coordinator finding (2026-12-23): `ruffle-tests/verify_output.py` has NO support for the `[shared_objects."localhost//NAME"]` toml key. Its
`load = "NAME"` preloads `NAME.sol` into the player's storage before the run; its `expected = "NAME"` compares the storage the run wrote with `NAME.sol`.
23 test dirs use it (`grep -rl shared_objects ruffle-tests/tests/swfs --include=test.toml`). So some rows that look like AMF0 bugs are only a missing
fixture: `avm1/shared_object_deserialize_amf0_date_reference_limit`, `_hidden_date_binding`, `_strict_array_date_fallback` and others print
`undefined` for the saved value. FP32 without the `.sol` prints the same as we do.
1. Read how Ruffle's runner does it (`tests/framework/src/{options,runner}*`, `flash-lso` crate, `core/src/avm{1,2}/globals/shared_object.rs`).
2. Implement `load`: hand the `.sol` to the runtime (native harness path only; the browser host hook `Module.swfSharedObjectHost` must be unaffected) and parse
   the LSO container + AMF0/AMF3 body into the storage model that `getLocal` reads. Implement `expected` as a graded check ONLY if you can state how a
   mismatch appears in the results; otherwise report the byte comparison in the row's detail without changing status, and say so.
3. **Named subtests**: `[subtests.initialize]` / `[subtests.reload]` (each with its own `output_path` and `shared_objects`) and
   `avm1/system_capabilities_player_type` (`[subtests.flash]`, `[subtests.air]`, `player_options.runtime = "AIR"`). Today only one is graded per dir.
   The variant machinery exists (`<test>__<variant>` rows; `SWFRecompDocs/plans/variant-grading.md`; the functions around `verify_output.py` lines 320–660):
   extend it. State which variant is canonical (the bare row), which new rows appear, and their status, by name. Do not rename any existing row.
4. Then fix the SharedObject behaviour rows that remain: `shared_object` (`size: 0`), `shared_object_self_ref`, `shared_object_deserialize_amf0_*`,
   `shared_object_localhost_network` (prints nothing: find out why), `avm2/shared_object` (`size` 299/330, we return 0).
Sibling **w1-avm1-amf0** owns the AMF0 value encoder/decoder core (Date/Array construction, reference table, XML attribute `toString` exceptions,
including their effect on `flush`). You own the container format, the storage model, `getSize`, and `verify_output.py`. Do not fix value-decoding order here:
where a row needs it, say "needs w1-avm1-amf0" in the ledger, and name every function you touch.
Gate: every `shared_object*`, `sharedobject*`, `lso`-named row in all suites, and every existing `__variant` row (its canonical/variant mapping must not move).
