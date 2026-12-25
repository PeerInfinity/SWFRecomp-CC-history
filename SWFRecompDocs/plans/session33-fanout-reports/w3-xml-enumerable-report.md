# w3-xml-enumerable: `propertyIsEnumerable` of XML and XMLList, and its neighbours

Status: final. The branch is merged with master `67753e2e` (results only since `97eb01fd`, the last tree with code changes, on which every "after" number was taken).

**New files:** none in the code. Beside this report: `w3-xml-enumerable/headline_rows.md` and `w3-xml-enumerable/xml_property_queries/` (`create_test_swf.py`, `test.swf`, `ours_before.txt`, `ours_after.txt`).

**Grading:** AVM2 runtime, so `categories=full`, both modes. No recompiler change.

## Verdicts

1. **`avm2/xml_property_is_enumerable`: GO, +1 trace row** (fail to pass, both modes).
2. **Neighbours: `hasOwnProperty`, `in`, the two prototypes and names inside a filter were wrong in several cases; all are fixed.** They follow avmplus's source, **not a Flash capture**: no corpus golden covers them. Clean master differs from the patched tree on 103 of the probe's 441 lines.
3. **`for..in`, `for each` and `setPropertyIsEnumerable`: already as in avmplus.** Nothing changed.
4. **Other failing rows (step 4): nothing taken.** 23 of the 27 bare rows in `s33-baseline-bare-rows.txt` are named in `NO_GO_REGISTER.md`. The other four are gnash rows with a verdict in earlier reports: `ButtonPropertiesTest`, `KeyEventOrder`, `DefineTextTest` (s32 `w1-gnash-input`, `w2-input-picks`) and `misc-mtasc.all/TextFieldTest` (device font height, s30 `w1-rm-avm1-gnash`).

## Expected-flip ledger

| axis | row | from | to |
|---|---|---|---|
| trace, graphics and no-graphics | `avm2/xml_property_is_enumerable` | `output_mismatch` | `pass` |
| pixels | none | | |

No loss is expected.

## The rule

- Upstream: test `d95259cc8`, fix `68e0cf9b9` (2026-12-24). avmplus: `XML.as` overrides `hasOwnProperty` and `propertyIsEnumerable` on both classes.
- **XML** (`XMLObject::XML_AS3_propertyIsEnumerable`): `ToString(P) == "0"`. Ours was right.
- **XMLList** (`XMLList_AS3_propertyIsEnumerable`): `ToNumber(P) >= 0 && ToNumber(P) < length`. So `0.5`, `""`, `null`, `false` and `"0x1"` count. Ours accepted digits only.
- **Through the prototype:** `Object.prototype.public::propertyIsEnumerable.call(xml, "0")` answered false because our three Object methods were visible to a purely public name. The read gave a method bound to `Object.prototype`, and `.call` cannot rebind that. In avmplus they are `AS3 function`s, and the public name is the prototype's function.

## What changed

| what | owner | avmplus source |
|---|---|---|
| XMLList index as a number | `avm2_xml.c` `avm2_xml_property_is_enumerable` | `XMLListObject.cpp:1188` |
| Object's `hasOwnProperty`, `isPrototypeOf`, `propertyIsEnumerable` are visible only with the AS3 namespace (the flag Array's methods already have) | `avm2_globals.c` `object_trio_set_as3_strict` | `Object.as:32-45` |
| `hasOwnProperty(QName)` uses the QName; it was turned into a string and answered false | `avm2_xml.c` `xml_has_names`, `xmlish_has_value` | `Toplevel.cpp:169` `ToXMLName` |
| `hasOwnProperty()`, `(null)`, `(undefined)` throw #1010; they answered false | same | same |
| a processing instruction is no longer found by its name | `xml_node_has_property`, `avm2_xml_has_property_mn` (`avm2_ops.c`) | `XMLObject.cpp:1001` |
| under `default xml namespace = u`, `"d" in xml` also finds a `d` without a namespace | `xml_has_names` | `Toplevel.cpp:255` `CoerceE4XMultiname` |
| `XML.prototype` and `XMLList.prototype` hold every method but `notification` and `setNotification`; they held 12 and 5 | `proto_add_xml_functions` | `XML.as:155-370`, `:440-654` |
| these functions throw #1034 on a receiver of another type (was #1004, or no error) | `this_xml_node`, `this_list` | `var x:XML = this` |
| a method called by its bare name in a filter, `list.(hasOwnProperty("@id"))`, binds to the item; it bound to the enclosing object | `avm2_xml_scope_defines_mn`, called from `scope_defines_mn` (`avm2_ops.c`) | `MethodEnv.cpp:1261` |
| `"7" in xml` goes on to the prototypes, `7 in xml` does not | `avm2_op_in` | `Toplevel.cpp:419` |

The filter change can reach real programs: `xml.item.(hasOwnProperty("@id"))` is a common idiom, and it answered for the wrong object. It also means that a bare `name`, `text` or `length` in a filter is now the item's, even when an outer variable has that name.

**Weakest point:** two rules read oddly and rest on the source alone.
- A QName passed to `hasOwnProperty` also matches the default namespace, so `xml.hasOwnProperty(new QName("v", "d"))` is true for a plain `<d>`.
- `new QName("u", "*")` matches any child.

If the capture disagrees, the only place to change is `xml_has_names`.

## Before and after

Before = clean master `a41ad895`; after = this branch on `97eb01fd`, with `--recompile`. Same box. Every row by name: `w3-xml-enumerable/headline_rows.md`.

| rows | graphics before | graphics after | no-graphics before | no-graphics after |
|---|---|---|---|---|
| `avm2/xml_property_is_enumerable` | mismatch | **pass** | mismatch | **pass** |
| the other 58 `avm2/xml*` | 58 pass | 58 pass | 58 pass | 58 pass |
| 177 `from_avmplus/e4x/**` | 177 pass | 177 pass | 177 pass | 177 pass |
| 81 neighbours in `avm2` (Proxy, Dictionary, JSON, namespaces, prototypes, enumeration, describeType) | not run | 81 pass | not run | 81 pass |
| 22 other `from_avmplus` rows whose source uses the three Object methods | not run | 22 pass | not run | 22 pass |
| 10 `regression` rows (`avm2_e4x_parse_bounded`, `avm2_misc_rules`, `avm2_findprop_this_resolution`, `avm2_callproplex_this`, `avm2_typed_nulls`, `avm2_weak_key_cycles`, `avm2_embed_bytearray`, `avm2_gc_string_survives_collect`, `avm2_sort_int_atoms`, `avm2_concat_identity`) | not run | 10 pass | not run | 10 pass |

- On the newer master `97eb01fd` I repeated only the headline row (still a mismatch) and the probe as the before leg.
- **Render canary, a subset:** 11 AVM2 members of the standing list, before and after on `97eb01fd`: 11 of 11 pictures identical, no trace change. I did not run the full canary; the patch has no drawing code.
- `avm2/sprite_with_frames` fails its picture (4,624 outliers) with and without the patch. It is in the baseline list.
- The three Object methods affect every AVM2 program, so the full CI run is the real gate for that change.
- Upstream Ruffle at download: `3901ab5e4`.

## New unclaimed leads

- **Property reads under a default namespace.** With `default xml namespace = "u"`, `xml.d` finds nothing for a `<d>` without a namespace. By `CoerceE4XMultiname` it should find it. Ruffle uses the default namespace alone ("exclusively"), and so do we. The probe has the lines; I left reads alone until there is a capture.
- **`({}).hasOwnProperty("hasOwnProperty")`** should be false by avmplus, because the method is not public. From our code (`avm2_vtable_find_public` ignores `as3_strict`) I expect true, for Array's methods too. Not measured.
- **Too few arguments to a prototype function** (`setPropertyIsEnumerable("x")`) should throw #1063. Ours returns undefined.

## LOCAL ORACLE REQUESTS

FLASH: `w3-xml-enumerable/xml_property_queries/test.swf`, trace, 1 frame, direct. Compare with `ours_after.txt` (441 lines). It is assembled from Python with `regression/_lib/abcasm.py`, because this box has no AS3 compiler. Most useful:

- the `QName(...)` lines of `hasOwnProperty`, above all `QName(v, d)` and `QName(u, *)`;
- the `throws 1010` and `throws 1034` lines;
- the `with (xml)` section;
- the `default xml namespace` section, with `xml.d.length()` (ours 0; avmplus's source says 1).

If it agrees, it can become `regression/avm2_xml_property_queries`. If the QName or namespace lines hold, Ruffle differs from Flash there and needs an entry in `RUFFLE_VS_FLASH_DIFFERENCES.md`; I added none without a capture.
