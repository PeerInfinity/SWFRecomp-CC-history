**AVM2 language core: Array length rules, conversion error frames, describeType, and small captured rules (IMPLEMENTATION, S to M each).**

1. `from_avmplus/as3/Array/length_mods` (5 lines): `Array.prototype.X` resolves to the bound AS3 method because the AS3 namespace is folded into public, and push/pop on array-likes with huge lengths follow uint wrap rules.
   It touches the inline cache: keep the fast path, and measure nothing slower than noise on a call-heavy test.
2. `avm2/number_convert_errors` (`ruffle_matched`, 78 missing frame lines, one mechanism): the stack frame of a throwing `toFixed` / `toPrecision` / `toExponential` follows the STATIC type (`int`, `uint`, `Number`). The
   recompiler knows the type of `int(x)` / `uint(x)` results.
3. `from_avmplus/regress/bug_539328` (3 lines): describeType spells a file-private class `::IBar`. wave 1 changed qualified names (`get_qualified_class_name`): re-measure, then list the blast radius before you change a
   shared name function.
4. `avm2/bytearray_read_write_bytes` (`ruffle_matched`, new upstream test, golden = FP32 exactly): nobody has looked at it.
5. Captured rules (`w1-local-oracles/w2-prep/avm2_misc/`): RegExp `\Z`; all `IGraphicsData` classes sealed (#1056); `URLStream.endian` messages; the `XML.setNotification` value and detail arguments. Compare each captured line
   with ours, fix the differences, and turn those sections into a `regression/` test.
6. `flash.xml.XMLDocument` read from AMF0 comes back as a String in AVM2 (`avm2_amf.c`, `M0_XML`): make it an XMLDocument.
7. Price only, no code: typed nulls (`coerce_to_primitive_side_effects_with_nulls`), `primitive_bound_methods`.
Out of scope: `eforin_*`, `bom`, `loader_load` (Flash is nondeterministic there), 64-bit sort. This needs `categories=full` on CI: run a broad argued sample of `from_avmplus` (Array, Number, regress, e4x) as your gate.
