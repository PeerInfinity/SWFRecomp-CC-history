# Session 31, wave 2: `w2-avm2-core` (AVM2 language core)

Base: `origin/master` = `c912f253`. The "before" copy is `dcdf7534`; the AVM2 changes between them are only the Loader's
http movies and `Security.sandboxType`. The gate, regression suite, canary and speed runs were made before `c912f253` was
merged. After the merge, the 12 headline rows and a 16-row overlap sample were re-run: no row worse.
Ruffle reference: `05ed8059a`. **Run `categories=full`, graphics mode.** No no-graphics-only code is touched.

New files:
- `ruffle-tests/tests/swfs/regression/avm2_misc_rules/{create_test_swf.py,output.txt,test.swf,test.toml}`

Also on the branch but, by the patch definition, NOT in the patch (append-only text; take them from the branch):
- one table row at the end of `ruffle-tests/tests/swfs/regression/README.md`
- one entry at the end of `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`

## Verdicts

| Item | Verdict | Result |
|---|---|---|
| 1 `as3/Array/length_mods` | GO | pass |
| 2 `number_convert_errors` | GO | pass |
| 3 `regress/bug_539328` | GO | pass; `describeType` only, no shared name function changed |
| 4 `bytearray_read_write_bytes` | GO | pass |
| 5 captured rules | GO | all lines of the four sections match; new fixture |
| 6 AMF0 XMLDocument | GO | `readObject` returns a `flash.xml.XMLDocument`; no row grades the type |
| 7 typed nulls, primitive bound methods | priced, NO-GO at this price | see below |
| rider: `all_classes/display` | GO | five rows that master (`dcdf7534`) broke pass again |

**The rider needs attention even if this patch is not applied.** `dcdf7534` gave `GraphicsPath` accessors for
`commands` and `data`; `describeType` then printed them twice, and `avm2/all_classes/display/swf{10,11,12,13,30}` fail on
clean master. The current CI baseline (`12953aa24`) predates it and still says pass.

## Before / after (same box, graphics mode, `--recompile`)

"Diff lines" counts both sides of `diff actual output.txt`.

| Test | Clean master | Patch |
|---|---|---|
| `from_avmplus/as3/Array/length_mods` | ruffle_matched, 10 | **pass, 0** |
| `avm2/number_convert_errors` | ruffle_matched, 78 | **pass, 0** |
| `from_avmplus/regress/bug_539328` | ruffle_matched, 6 | **pass, 0** |
| `avm2/bytearray_read_write_bytes` | ruffle_matched, 437 | **pass, 0** |
| `regression/avm2_misc_rules` (new) | fail, 31 | **pass, 0** |
| `avm2/all_classes/display/swf10`, `swf11`, `swf12`, `swf13`, `swf30` | fail, 2 each | **pass, 0** |
| `avm2/amf0_date_xml_reference` | pass | pass |
| `avm2/xml_notification_bubbling` | pass | pass |

## Expected-flip ledger

Trace axis, caused by this patch:
- ruffle_matched to pass: `from_avmplus/as3/Array/length_mods`, `avm2/number_convert_errors`,
  `from_avmplus/regress/bug_539328`, `avm2/bytearray_read_write_bytes`.
- new pass: `regression/avm2_misc_rules`.
- fail (on `dcdf7534`) to pass: `avm2/all_classes/display/swf10`, `swf11`, `swf12`, `swf13`, `swf30`. Against the older CI
  baseline these show no change.

Trace axis, NOT from this patch. They are already so on clean master, but the CI baseline is older and will show them:
- to pass: `avm2/amf0_date_xml_reference`, `avm2/enum_string_values`, `avm2/graphics_data_properties`,
  `avm2/regexp_input_anchors`, `from_avmplus/as3/Array/bug_535446`, `from_avmplus/e4x/XML/setNotification`.
  This list holds only rows I ran; other rows that `dcdf7534` changed can appear too. `avm2/loader_applicationDomain`
  also passes now and fails in the baseline; I did not trace which commit did it (it was not in my before copy's runs).
- fail to ruffle_matched: `avm2/graphics_draw_graphics_data`.

Pixel axis: none. Losses: none expected.

## Checks

- **Reach prescreen.** 3,415 SWFs scanned for each changed rule, 0 parse errors. Every AVM2 / from_avmplus row a rule
  can reach was run: 133 rows. A call site that names an Array method without the AS3 namespace exists in only 19 SWFs
  (`mops/*`, four avm2 rows, `length_mods`, one regression row).
- **Gate.** Those 133 plus 72 sampled rows (Array, Number, regress, e4x, Vector, Definitions, RuntimeErrors,
  ObjectObjects, ByteArray, and avm2 array / regexp / xml / string / json rows): 205 run. One regression of my own
  (`xml_notification_bubbling`) was found and fixed, and it narrowed the `setName` rule. No row is worse than clean
  master. The gate ran before that last fix and before the AVM1-only merge. The rows using `setNotification` were re-run
  after the fix, and the headline rows after both.
- **Regression suite**: the 69 `avm2_*` fixtures, 69 pass. The AVM1 fixtures were not run (no AVM1 code changed).
- **Graphics canary**: the 51 `avm2/` and `regression/avm2_*` members, 51 of 51 comparisons md5-identical, no status
  change. The AVM1, `visual`, `from_shumway`, `text` and `fonts` members were not run (those suites were not downloaded).
- **Speed.** Wall-clock runs on this box vary by 4 to 8%, so these are callgrind instruction counts:

| Program | Before | After | Change |
|---|---|---|---|
| `avm2_array_growth_bounded` (about 5M Array / Vector calls) | 10,598,365,639 | 10,599,409,932 | +0.01% |
| `as3/Vector/nested` | 8,045,324,673 | 8,045,526,647 | +0.003% |
| `mops/mops_basics` (Array calls WITHOUT the AS3 namespace) | 14,317,816,613 | 15,307,335,308 | **+6.9%** |

  Ordinary call sites keep the inline cache. A site without the AS3 namespace now finds the prototype function, as in
  Flash, and is no longer cached: that is the +6.9%. Completion mechanism if it ever matters: cache the prototype hit too.

## What was changed

**1. Array.** `Avm2PropEntry` has a new flag, `as3_strict`, set on Array's methods. `avm2_vtable_find_mn` skips such an
entry when the site does not name the AS3 namespace, so the prototype function is found. New generic prototype
`push` / `pop` / `shift` / `unshift` work on any object with a `length`, read as uint and wrapping at 2^32.
Limits: a name computed at run time (`a["push"]`) and `hasOwnProperty("push")` still see the AS3 method. Only these four
methods got a generic version; the others still ignore a non-Array receiver.

**2. Convert frames.** The recompiler marks `AS3::toFixed` / `toPrecision` / `toExponential` calls whose receiver is
statically `int` or `uint`, or is the result of `int(x)` / `uint(x)`, and emits `avm2_op_call_int_convert` /
`avm2_op_call_uint_convert`, which add the outer frame. Class and script initializers are left out, because avmplus
interprets them and does not early-bind; that follows from its design and is unverified by a capture. Typed variables
follow the same rule, also without a capture.

**3. describeType.** A class in a private namespace with an empty URI prints as `::Name`. Blast radius: 160 such classes in
93 SWFs, and `bug_539328` is the only one that uses `describeType`. `avm2_class_qname_buf` /
`avm2_class_qname_colons_buf` (26 uses: stack frames, error text) and `getQualifiedClassName` were left alone.

**4. readBytes / writeBytes.** The order of the range checks (#2006, #2030), growth for a zero-length read, and when the
position moves. The two functions are shared with Socket and URLStream.

**5. Captured rules.** `\Z`; seven `IGraphicsData` classes sealed and final; `URLStream.endian = null`; `setNotification`:
`textSet` targets the text node, `replace()` / `setChildren()` / `addNamespace()` / `removeNamespace()` send their commands,
and `nameSet` has the right detail. Inferred, not captured: `textSet` + `nodeChanged` when a string replaces an existing
child through `*`; the element as target when the text is empty.

**6. AMF0.** Marker 0x0F constructs an `XMLDocument`. Checked with a temporary print: all four reads in
`amf0_date_xml_reference` gave class `XMLDocument`. Markup the parser rejects now throws from `readObject`, where it used
to come back as a String.

## Patch scope

- `avm2_class.{c,h}`: `mn_has_as3_ns` (new), `avm2_vtable_find_mn`, the override arm of `avm2_vtable_add_traits`
- `avm2_array.c`: `generic_receiver`, `gen_*`, `array_proto_{push,pop,shift,unshift}` (new), `avm2_register_array`
- `avm2_ops.{c,h}`: `call_convert_framed`, `avm2_op_call_{int,uint}_convert` (new); `avm2_number.c`: comment only
- `avm2_globals.c`: `dt_class_qname`, `dt_mn_name_buf`, `dt_collect_vtable`
- `avm2_bytearray.c`: `ba_write_bytes_native`, `ba_read_bytes_native`; `avm2_regexp.c`: the anchor rewrite
- `avm2_display.c`: `us_set_endian`, `avm2_graphics_register` (flags), comments. No graphics bounds or hit-test code
- `avm2_xml.c`: `xml_notify_text`, `xml_notify_namespace` (new), `xml_set_local`, `list_set_index`, `n_xml_set_name`,
  `n_xml_set_namespace`, `n_xml_add_namespace`, `remove_namespace_rec`, `n_xml_replace`, `avm2_xmldocument_new` (new)
- `avm2_amf.c`: `rd0_value`; `avm2_e4x.h`: one declaration
- `abc_emit.cpp`: `intConvertKind` (new), `analyzeSlotSpec`, `emitOp`, `emitMethodBody`

## Item 7 prices (no code)

- **Typed nulls** (`avm2/coerce_to_primitive_side_effects_with_nulls`, 4 lines wrong of 37): **L**. A `toString` that returns
  a null typed as an object is not a primitive (#1050), while a String null is. `Avm2Value` has one null kind, so this needs
  a second one through every coerce, compare and slot default.
- **`avm2/primitive_bound_methods`** (1 line wrong of 11): **L**. Flash gives two evaluations of `"ab" + "c"` the same bound
  method; we cache per string pointer. It needs Flash's string identity rules, not a wider cache key.

These line counts come from the earlier sessions' reports; neither test was re-run.

## Refutations

- "78 missing frame lines need the runtime type": no, `int`, `uint` and `Number` share a runtime class; only the recompiler
  can tell them apart.
- "`nameSet` detail is the old name": only for a string argument. After `setName(QName)` it is the new name
  (`avm2/xml_notification_bubbling`).
- "All `IGraphicsData` classes are unsealed here": `GraphicsPath` was already sealed.

## Unfinished

Nothing in items 1 to 6. The four sections of the capture that are not mine (triangles, BitmapData destinations and
perlin noise, filter strength, TextField edits) still differ from Flash and belong to the sibling slots.

## New unclaimed leads

- AMF3 marker 0x07 (XMLDocument) is read as an E4X `XML` (`avm2_amf.c`, `M3_XMLDOC`). Probably an XMLDocument in Flash.
- Writing an `XMLDocument` with `writeObject` has no XMLDocument arm in either AMF version, only one for E4X `XML`.
- The other generic Array prototype functions (`join`, `slice`, `reverse`, ...) ignore array-like receivers.

## LOCAL ORACLE REQUESTS

1. A file-private class with an empty namespace URI (the `bug_539328` SWF's `IBar`): `getQualifiedClassName`, its stack
   frame, the #1034 and #1069 messages, and a method return type in `describeType`.
2. `readObject` of AMF0 0x0F and AMF3 0x07: `getQualifiedClassName(result)`, and malformed markup. Then the bytes
   `writeObject(new XMLDocument("<a/>"))` gives in both encodings.
3. `setNotification`: `x.* = "s"` over an existing child, `x.c = ""`, `replace("d", "text")`, `appendChild("text")`.
4. Frames of `var i:int; i.toFixed(-1)`, of a `uint` parameter, and of `int(5).toFixed(-1)` in a static initializer.
5. Run `regression/avm2_misc_rules/test.swf` itself: its SWF was cut down from the captured one, so its golden is the
   capture's lines and not a direct recording.

## FLASH_FIXES candidates

None.
