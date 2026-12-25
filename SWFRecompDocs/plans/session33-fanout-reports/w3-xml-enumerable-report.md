# SECOND DELIVERY: w3-xml-enumerable: `propertyIsEnumerable` of XML and XMLList, and its neighbours

Status: final. This patch replaces the first one (`279470de`) as a whole. The branch is merged with master `67753e2e`, the newest when I ended.

**New files (code):** `ruffle-tests/tests/swfs/regression/avm2_xml_property_queries/` (`create_test_swf.py`, `test.swf`, `output.txt`, `test.toml`).

**Docs changed (append only):** `ruffle-tests/tests/swfs/regression/README.md`, `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`. They are not in the main patch; `w3-xml-enumerable-docs.patch` has them.

**New files beside this report:** `w3-xml-enumerable-docs.patch`, `w3-xml-enumerable/headline_rows.md`, `w3-xml-enumerable/xml_property_queries/` (the captured probe) and `w3-xml-enumerable/default_ns_names/` (a new probe, not captured).

**Grading:** AVM2 runtime, so `categories=full`, both modes. No recompiler change.

## Verdicts

1. **`avm2/xml_property_is_enumerable`: GO, +1 trace row** (fail to pass, both modes).
2. **Neighbours: GO, all 441 lines of the capture agree** (first delivery 428, clean master 325). It is now `regression/avm2_xml_property_queries`, +1 new row.
3. **`setPropertyIsEnumerable` on an XML or XMLList throws #1056.** Fixed. My first report said ours was already as in avmplus; that was wrong.
4. **A default XML namespace is added to a name, and a QName is left alone.** Fixed for reads, writes, `delete`, `..`, `with` and filters.
5. **No upstream golden contradicts rule 4.** See "Goldens with a default namespace".
6. **Other failing rows (step 4): nothing taken.** 23 of the 27 bare rows in `s33-baseline-bare-rows.txt` are named in `NO_GO_REGISTER.md`. The other four are gnash rows with a verdict in earlier reports: `ButtonPropertiesTest`, `KeyEventOrder`, `DefineTextTest` (s32 `w1-gnash-input`, `w2-input-picks`) and `misc-mtasc.all/TextFieldTest` (device font height, s30 `w1-rm-avm1-gnash`).

## Expected-flip ledger

| axis | row | from | to |
|---|---|---|---|
| trace, graphics and no-graphics | `avm2/xml_property_is_enumerable` | `output_mismatch` | `pass` |
| trace, graphics and no-graphics | `regression/avm2_xml_property_queries` | (new row; fails on clean master) | `pass` |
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
| `elements("d")` ignores the default namespace | `n_xml_elements`, `n_list_elements` | `XMLObject.cpp:1688` |
| `hasOwnProperty(QName)` uses the QName; it was turned into a string and answered false | `avm2_xml.c` `xml_has_name`, `xmlish_has_value` | `Toplevel.cpp:169` `ToXMLName` |
| `hasOwnProperty()`, `(null)`, `(undefined)` throw #1010; they answered false | same | same |
| a processing instruction is no longer found by its name | `xml_node_has_property`, `avm2_xml_has_property_mn` (`avm2_ops.c`) | `XMLObject.cpp:1001` |
| under `default xml namespace = u`, `"d" in xml` also finds a `d` without a namespace | `xml_has_name` | `Toplevel.cpp:255` `CoerceE4XMultiname` |
| `XML.prototype` and `XMLList.prototype` hold every method but `notification` and `setNotification`; they held 12 and 5 | `proto_add_xml_functions` | `XML.as:155-370`, `:440-654` |
| these functions throw #1034 on a receiver of another type (was #1004, or no error) | `this_xml_node`, `this_list` | `var x:XML = this` |
| a method called by its bare name in a filter, `list.(hasOwnProperty("@id"))`, binds to the item; it bound to the enclosing object | `avm2_xml_scope_defines_mn`, called from `scope_defines_mn` (`avm2_ops.c`) | `MethodEnv.cpp:1261` |
| `"7" in xml` goes on to the prototypes, `7 in xml` does not | `avm2_op_in` | `Toplevel.cpp:419` |

The filter change can reach real programs: `xml.item.(hasOwnProperty("@id"))` is a common idiom, and it answered for the wrong object. It also means that a bare `name`, `text` or `length` in a filter is now the item's, even when an outer variable has that name.

## What the capture proves, and what it does not

- **Proved:** every rule the 441 lines touch, with the two that read oddly: `hasOwnProperty(new QName("v", "d"))` is true for a plain `<d>`, and `new QName("u", "*")` matches any child.
- **From the source only:** names with a namespace SET. The probe's static names are public QNames, which AS3 compilers do not write for `xml.d`. For a set, avmplus adds the default namespace, so `xml.d` finds both `<d>` and `<u::d>`.
  Before, ours found only `<u::d>`. Real programs meet this rule when they use `default xml namespace`; the weakest point of the patch is here.
- **From the source only:** the namespace of new children and attributes, and `elements()`.
- `w3-xml-enumerable/default_ns_names` has a line for each of these (167 lines).

## Goldens with a default namespace

Five goldens name `default xml namespace` in their source; all five pass in both modes.

| golden | what it says about rule 4 |
|---|---|
| `avm2/xml_descendants` | agrees: `nsXml.vertices` and `nsXml..vertices` find elements of the default namespace, so the name is a set with the default one added. No element without a namespace is looked up there, so it cannot tell "added" from "alone" |
| `from_avmplus/e4x/Statements/e12_1` | agrees: `x1.a = "foo"` then `x1["a"]`, and `x1.b` under a default namespace |
| `from_avmplus/e4x/Types/e9_1_1_9` | compares whole elements; no name is looked up |
| `from_avmplus/e4x/Expressions/e11_3_1` | the statement is commented out |
| `avm2/verify_dxns_without_flag` | tests the VerifyError only |

## Before and after

Before = clean master `a41ad895`; after = this patch on `67753e2e`, with `--recompile`. Same box. Every row by name: `w3-xml-enumerable/headline_rows.md`.

| rows | graphics before | graphics after | no-graphics before | no-graphics after |
|---|---|---|---|---|
| `avm2/xml_property_is_enumerable` | mismatch | **pass** | mismatch | **pass** |
| the other 58 `avm2/xml*` | 58 pass | 58 pass | 58 pass | 58 pass |
| 177 `from_avmplus/e4x/**` | 177 pass | 177 pass | 177 pass | 177 pass |
| `regression/avm2_xml_property_queries` (new) | not run | **pass** | mismatch, 116 lines | **pass** |
| 81 neighbours in `avm2` (Proxy, Dictionary, JSON, namespaces, prototypes, enumeration, describeType) | not run | 81 pass | not run | 81 pass |
| 22 other `from_avmplus` rows whose source uses the three Object methods | not run | 22 pass | not run | 22 pass |
| 10 `regression` rows (`avm2_e4x_parse_bounded`, `avm2_misc_rules`, `avm2_findprop_this_resolution`, `avm2_callproplex_this`, `avm2_typed_nulls`, `avm2_weak_key_cycles`, `avm2_embed_bytearray`, `avm2_gc_string_survives_collect`, `avm2_sort_int_atoms`, `avm2_concat_identity`) | not run | 10 pass | not run | 10 pass |

- On the newer master `97eb01fd` (no code change since) I repeated only the headline row (still a mismatch) and the new fixture as the before leg.
- `avm2/array_enumeration` first stopped with a missing folder in no-graphics: both modes began with that row at the same moment, and `--recompile` in one removed the folder of the other. Run again alone it passes; the table has that result.
- **Render canary, a subset:** 11 AVM2 members of the standing list, before and after on `97eb01fd`: 11 of 11 pictures identical, no trace change. That was the first delivery's code; I did not repeat it. I did not run the full canary; the patch has no drawing code.
- `avm2/sprite_with_frames` fails its picture (4,624 outliers) with and without the patch. It is in the baseline list.
- The three Object methods affect every AVM2 program, so the full CI run is the real gate for that change.
- Upstream Ruffle at download: `3901ab5e4`.

## New unclaimed leads

- **`child(QName)`, `descendants(QName)`, `attribute(QName)`.** By avmplus they add the default namespace too, as `hasOwnProperty(QName)` does: `xml.child(new QName("v", "d"))` would find a plain `<d>`. Ours finds nothing. Not changed: no capture, and no brief asked for it. The new probe has the lines.
- **An item appended through a list under a default namespace.** `r.x[0] = "t"` with no `<x>` yet: avmplus names the new child after the FIRST namespace of the set (`XMLListObject.cpp:307`, `E4XNode.cpp:318`), so usually none. Ours takes the default namespace, as on master. Place: `target_prop_namespace`.
- **`({}).hasOwnProperty("hasOwnProperty")`** should be false by avmplus, because the method is not public. From our code (`avm2_vtable_find_public` ignores `as3_strict`) I expect true, for Array's methods too. Not measured.
- **Too few arguments to a prototype function** (`setPropertyIsEnumerable("x")`) should throw #1063. Ours returns undefined.

## LOCAL ORACLE REQUESTS

FLASH: `w3-xml-enumerable/default_ns_names/test.swf`, trace, 1 frame, direct. Compare with `default_ns_names/ours.txt` (167 lines). `set:d` is a static name over the namespaces {public, "w"}, what an AS3 compiler writes; `d` is a public QName.

- Expected to agree if avmplus's source holds: everything but the lines below.
- **Expected to differ** (Flash 1, ours 0), the lead above: `xml.child(QName(v, d))` and `xml.descendants(QName(v, d))` in both sections, and `xml.child(QName(v, e))` and `xml.descendants(QName(v, e))` in the second.
- **Expected to differ** too: `r.set:x[0] = "t"` in the second section (Flash `<x>t</x>`, ours in the namespace `u`), the second lead.
- If the `set:` lines of the second section disagree, the place to change is the end of `avm2_e4x_name_from_mn`.
