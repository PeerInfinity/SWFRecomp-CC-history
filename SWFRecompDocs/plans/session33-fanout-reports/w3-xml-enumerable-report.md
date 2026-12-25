# THIRD DELIVERY: w3-xml-enumerable: `propertyIsEnumerable` of XML and XMLList, and its neighbours

Status: final. **Both patches hold only the difference to the second delivery (`d1e5f22c`); apply them after it.** The second delivery was not on master when I ended (`7bd84834`), so I did not merge master. `w3-xml-enumerable.patch` applies to `7bd84834` plus the second delivery's patch; I checked that. The tests ran on the branch, without the three commits that master has more.

**New files (code, this delivery):** `ruffle-tests/tests/swfs/regression/avm2_xml_default_ns_names/` (`create_test_swf.py`, `test.swf`, `output.txt`, `test.toml`). The second delivery added `regression/avm2_xml_property_queries/`.

**Docs changed:** `regression/README.md` (one row more) and `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` (the entry of the second delivery is extended). They are in `w3-xml-enumerable-docs.patch`.

**Grading:** AVM2 runtime, so `categories=full`, both modes. No recompiler change.

## Verdicts

1. **`avm2/xml_property_is_enumerable`: GO, +1 trace row** (fail to pass, both modes).
2. **Third delivery: GO, a contained fix.** Both captures agree in full: `default_ns_names` 167 of 167 lines (second delivery 146), `xml_property_queries` 441 of 441. +1 new row.
3. **No corpus golden contradicts either capture.** All rows of the gate pass, so no rule was left alone.
4. **`setPropertyIsEnumerable` on an XML or XMLList throws #1056** (second delivery).
5. **A default XML namespace is added to a name, and a QName is left alone** (second delivery; confirmed by the new capture, for names with a namespace set too).
6. **Other failing rows (step 4): nothing taken.** 23 of the 27 bare rows in `s33-baseline-bare-rows.txt` are named in `NO_GO_REGISTER.md`. The other four are gnash rows with a verdict in earlier reports: `ButtonPropertiesTest`, `KeyEventOrder`, `DefineTextTest` (s32 `w1-gnash-input`, `w2-input-picks`) and `misc-mtasc.all/TextFieldTest` (device font height, s30 `w1-rm-avm1-gnash`).

## Expected-flip ledger

The first two rows belong to the second delivery. Only the third is new.

| axis | row | from | to |
|---|---|---|---|
| trace, graphics and no-graphics | `avm2/xml_property_is_enumerable` | `output_mismatch` | `pass` |
| trace, graphics and no-graphics | `regression/avm2_xml_property_queries` | (new row; fails on clean master) | `pass` |
| trace, graphics and no-graphics | `regression/avm2_xml_default_ns_names` | (new row; 21 lines differ on the second delivery) | `pass` |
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
| `setPropertyIsEnumerable` on an XML or XMLList throws #1056 | `avm2_globals.c` `object_proto_set_property_is_enumerable` | `ScriptObject.cpp:360` |
| the default namespace is added to every name but a static QName (new field `E4XName.extra_uri`); it replaced the name's own namespaces | `avm2_e4x.c` `avm2_e4x_name_from_mn`, `avm2_e4x_matches_name`, `avm2_e4x_name_use_set` | `Toplevel.cpp:255` `CoerceE4XMultiname` |
| a new child gets the name's own namespace if it has one only, else the default one; a new attribute never gets the default one | `avm2_xml.c` `name_namespace` | `XMLObject.cpp:645`, `:722` |
| `child(QName)` and `descendants(QName)` add the default namespace (third delivery) | `avm2_xml.c` `name_from_arg` | `Toplevel.cpp:169`, `:255` |
| `attribute("b")` looks in the default namespace alone (third delivery) | `attribute_name_from_arg` | `Toplevel.cpp:113`, `XMLObject.cpp:2908` |
| an item appended to a list takes the first namespace of the name, never the default one (third delivery) | `target_prop_namespace` | `XMLListObject.cpp:307`, `E4XNode.cpp:318` |
| `toXMLString` prints no `xmlns=""` (third delivery) | `avm2_e4x.c` `to_xml_string_inner` | `XMLObject.cpp:1336` |
| `elements("d")` ignores the default namespace | `n_xml_elements`, `n_list_elements` | `XMLObject.cpp:1688` |
| `hasOwnProperty(QName)` uses the QName; it was turned into a string and answered false | `avm2_xml.c` `name_from_arg`, `xmlish_has_value` | `Toplevel.cpp:169` `ToXMLName` |
| `hasOwnProperty()`, `(null)`, `(undefined)` throw #1010; they answered false | same | same |
| a processing instruction is no longer found by its name | `xml_node_has_property`, `avm2_xml_has_property_mn` (`avm2_ops.c`) | `XMLObject.cpp:1001` |
| under `default xml namespace = u`, `"d" in xml` also finds a `d` without a namespace | `name_from_arg` | `Toplevel.cpp:255` `CoerceE4XMultiname` |
| `XML.prototype` and `XMLList.prototype` hold every method but `notification` and `setNotification`; they held 12 and 5 | `proto_add_xml_functions` | `XML.as:155-370`, `:440-654` |
| these functions throw #1034 on a receiver of another type (was #1004, or no error) | `this_xml_node`, `this_list` | `var x:XML = this` |
| a method called by its bare name in a filter, `list.(hasOwnProperty("@id"))`, binds to the item; it bound to the enclosing object | `avm2_xml_scope_defines_mn`, called from `scope_defines_mn` (`avm2_ops.c`) | `MethodEnv.cpp:1261` |
| `"7" in xml` goes on to the prototypes, `7 in xml` does not | `avm2_op_in` | `Toplevel.cpp:419` |

The filter change can reach real programs: `xml.item.(hasOwnProperty("@id"))` is a common idiom, and it answered for the wrong object. It also means that a bare `name`, `text` or `length` in a filter is now the item's, even when an outer variable has that name.

## What the captures prove

Two Flash Player 32 captures, both in `SWFRecomp-CC-history:SWFRecompDocs/plans/session33-fanout-reports/wave-3-captures/xml/`:

- `xml_property_queries.trace.txt`: 441 of 441 lines agree.
- `default_ns_names.trace.txt`: 167 of 167 lines agree. The second delivery had 146. Names with a namespace SET, the weakest point of the second delivery, were right.
- The lines labelled `attribute("@b")`, `("@c")`, `("@g")` are the calls `attribute("b")`, `("c")`, `("g")`: my script strips the `@`.
- "Another prefix form" was not a prefix rule. Flash printed `<x>` where ours printed `<aaa:x xmlns:aaa="u">`, because the appended item has no namespace there.

## Goldens with a default namespace

Five goldens name `default xml namespace` in their source; all five pass in both modes.

| golden | what it says about the added default namespace |
|---|---|
| `avm2/xml_descendants` | agrees: `nsXml.vertices` and `nsXml..vertices` find elements of the default namespace, so the name is a set with the default one added. No element without a namespace is looked up there, so it cannot tell "added" from "alone" |
| `from_avmplus/e4x/Statements/e12_1` | agrees: `x1.a = "foo"` then `x1["a"]`, and `x1.b` under a default namespace |
| `from_avmplus/e4x/Types/e9_1_1_9` | compares whole elements; no name is looked up |
| `from_avmplus/e4x/Expressions/e11_3_1` | the statement is commented out |
| `avm2/verify_dxns_without_flag` | tests the VerifyError only |

## Before and after

Before = clean master `a41ad895`; after = the third delivery, with `--recompile`. Same box. Every row by name: `w3-xml-enumerable/headline_rows.md`.

| rows | graphics before | graphics after | no-graphics before | no-graphics after |
|---|---|---|---|---|
| `avm2/xml_property_is_enumerable` | mismatch | **pass** | mismatch | **pass** |
| the other 58 `avm2/xml*` | 58 pass | 58 pass | 58 pass | 58 pass |
| 177 `from_avmplus/e4x/**` | 177 pass | 177 pass | 177 pass | 177 pass |
| `regression/avm2_xml_property_queries` (new) | not run | **pass** | mismatch, 116 lines | **pass** |
| `regression/avm2_xml_default_ns_names` (new) | not run | **pass** | not run | **pass** |
| 81 neighbours in `avm2` (Proxy, Dictionary, JSON, namespaces, prototypes, enumeration, describeType) | not run | 81 pass | not run | 81 pass |
| 22 other `from_avmplus` rows whose source uses the three Object methods | not run | 22 pass | not run | 22 pass |
| 10 `regression` rows (`avm2_e4x_parse_bounded`, `avm2_misc_rules`, `avm2_findprop_this_resolution`, `avm2_callproplex_this`, `avm2_typed_nulls`, `avm2_weak_key_cycles`, `avm2_embed_bytearray`, `avm2_gc_string_survives_collect`, `avm2_sort_int_atoms`, `avm2_concat_identity`) | not run | 10 pass | not run | 10 pass |

- On the newer master `97eb01fd` (no code change since) I repeated only the headline row (still a mismatch) and the new fixture as the before leg.
- **Render canary, a subset:** 11 AVM2 members of the standing list, before and after on `97eb01fd`: 11 of 11 pictures identical, no trace change. That was the first delivery's code; I did not repeat it for the later ones. I did not run the full canary; the patch has no drawing code.
- `avm2/sprite_with_frames` fails its picture (4,624 outliers) with and without the patch. It is in the baseline list.
- The three Object methods affect every AVM2 program, so the full CI run is the real gate for that change.
- Upstream Ruffle at download: `3901ab5e4`.

## New unclaimed leads

- **`attribute("@b")`** with the `@` in the argument: avmplus keeps the `@` in the name (`Toplevel.cpp:345`), so it should find nothing. Ours drops it. No capture has this call.
- **`replace("b", v)` under a default namespace:** avmplus makes a QName of the string (`XMLObject.cpp:2253`), so it should replace names in the default namespace only. Ours also replaces a plain `<b>`. No capture has this call.
- **`({}).hasOwnProperty("hasOwnProperty")`** should be false by avmplus, because the method is not public. From our code (`avm2_vtable_find_public` ignores `as3_strict`) I expect true, for Array's methods too. Not measured.
- **Too few arguments to a prototype function** (`setPropertyIsEnumerable("x")`) should throw #1063. Ours returns undefined.

## LOCAL ORACLE REQUESTS

None. Both probes have been captured and both are regression movies now.
