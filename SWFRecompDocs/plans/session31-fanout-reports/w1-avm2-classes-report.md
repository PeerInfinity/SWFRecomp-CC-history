# s31 w1-avm2-classes — AVM2 value classes: enum strings, Date, RegExp, XMLList put, Sprite/SimpleButton/Stage

Slot `w1-avm2-classes`, wave 1 (IMPLEMENTATION). Box: SETUP_STATUS all OK (apt, Pillow, Dawn).
Base: `origin/master` `f5e4b8a4`. **The patch also applies cleanly to master `0d4c9e00`** (after other slots landed); there I
rebuilt the recompiler and ran the 13 headline rows plus 6 neighbours in graphics mode, and all were `pass` or `ruffle_matched`. Corpus: Ruffle `3e5914c74`.

**Verdict: GO on all five rules. All 13 headline rows go from `output_mismatch` to `pass`, exact against the FP32 goldens.
No gate row changed status. Render canary: 286 of 286 comparisons byte-identical.**

**New files (all under this directory, nothing else is new):**
- `SWFRecompDocs/plans/session31-fanout-reports/w1-avm2-classes-report.md` (this file)
- `SWFRecompDocs/plans/session31-fanout-reports/w1-avm2-classes.patch`

No new `.c`/`.h`, no `verify_output.py` change, no canary-list change, no `fixes.json` change.
**One recompiler change** (`SWFRecomp/src/abc/abc_timeline.cpp`): CI must rebuild `SWFRecomp`, and a local run needs
`--recompile`. C generated before this patch still compiles (the new struct field is last and reads as 0).
`swf_core.c`, `tag_stubs.c` and the `NO_GRAPHICS` arms are untouched.

## 1. Per-test before / after

Same box, `--mode=graphics`; before = clean `origin/master`. "Lines" = matching / expected.

| `avm2/` test | rule | before | after |
|---|---|---|---|
| `enum_string_values` | 1 | output_mismatch, 199 / 757 | **pass** |
| `graphics_data_properties` | 1 | output_mismatch, 39 / 1346 | **pass** |
| `stage_align_scale_mode` | 1 | output_mismatch, 28 / 144 | **pass** |
| `date_parse_formats` | 2 | output_mismatch, 113 / 152 | **pass** |
| `date_invalid` | 2 | output_mismatch, 376 / 465 | **pass** |
| `regexp_input_anchors` | 3 | output_mismatch, 86 / 209 | **pass** |
| `regexp_split_empty_match` | 3 | output_mismatch, 162 / 264 | **pass** |
| `xml_list_put` | 4 | output_mismatch, 2458 / 2668 | **pass** |
| `get_qualified_class_name` | 4 | output_mismatch, 22 / 24 | **pass** |
| `get_qualified_super_class_name` | 4 | output_mismatch, 18 / 22 | **pass** |
| `sprite_properties` | 5 | output_mismatch, 1 / 72 | **pass** |
| `simplebutton_properties` | 5 | output_mismatch, 38 / 59 | **pass** |
| `graphics_path_swf_12` | 5 | output_mismatch, 0 / 6 | **pass** |

`date_parse_formats`, `date_invalid`, `xml_list_put`, `graphics_data_properties` and `stage_align_scale_mode` are
`known_failure` in Ruffle; we now match FP32 there, not Ruffle.

## 2. EXPECTED-FLIP LEDGER

**Trace, both modes, fail → pass (13 rows):** `avm2/enum_string_values`, `avm2/graphics_data_properties`,
`avm2/stage_align_scale_mode`, `avm2/date_parse_formats`, `avm2/date_invalid`, `avm2/regexp_input_anchors`,
`avm2/regexp_split_empty_match`, `avm2/xml_list_put`, `avm2/get_qualified_class_name`,
`avm2/get_qualified_super_class_name`, `avm2/sprite_properties`, `avm2/simplebutton_properties`,
`avm2/graphics_path_swf_12`.
All 13 were run on the committed code in both modes, graphics with `--recompile`: 13 / 13 pass in each.

**Trace, pass → fail:** none expected. **Pixels:** no moves expected.

**CI must run `categories=full`** (AVM2 runtime and recompiler emission change).

## 3. What changed, per rule

### Rule 1 — enum strings: one table
`avm2_error.c` has `ENUM_PARAMS` and `avm2_enum_param()` / `avm2_enum_name()` (declared in `avm2_error.h`). A row holds the
accepted values, the name in #2008, and the name in #2007. What the goldens show:
- **The match is exact, case included.** Our Stage setters folded case.
- **Two kinds of check.** A *native* setter answers null/undefined with TypeError #2007 and a bad value with #2008. A
  *playerglobal ActionScript* setter (all `IGraphicsData` classes) answers all three with #2008 thrown through
  `Error$/throwError()`.
- **`endian`** is called `endian` in #2007 but **`type`** in #2008.
- `stage.align` is not an enum: any string is accepted, case-insensitively by letter; only null/undefined throw (#2007).

Sites on the table: `ByteArray`/`Socket`/`URLStream.endian`, `Stage.scaleMode`/`displayState`, `GraphicsStroke.scaleMode`/
`caps`/`joints`, `GraphicsGradientFill.type`/`spreadMethod`/`interpolationMethod`, `GraphicsPath.winding`,
`GraphicsTrianglePath.culling` (setter and constructor). The other enum setters in `enum_string_values` (TextField,
TextFormat, blendMode, …) already matched, so I did not move them onto the table.

The same goldens also needed:
- `ByteArray.compress/deflate` and `uncompress/inflate` errors show the `_compress()` / `_uncompress()` frame.
- `new GraphicsGradientFill(…, matrix)` coerces `matrix` to `flash.geom.Matrix` (#1034) inside the constructor.
- `GraphicsPath.moveTo` etc. on a fixed vector throw #1126 from the `Vector$int` / `Vector$double` `push()` frame.
- `Stage.showDefaultContextMenu` exists (default true).

`drawGraphicsData` is not edited (sibling-owned): the values stay in the dynamic slots it already reads.

### Rule 2 — Date
- **`Date.parse` is now a character scanner** instead of a whitespace-token parser; its rules are in the comment above
  `parse_full_date`. What a number means depends on the separators around it and on which fields are still missing. `GMT`
  alone does nothing ("Apr 12 2006 GMT" is local time), `UTC` is a zero offset, and a year below 100 is 19xx. The rules
  were inferred from the goldens; I did not read the avmplus source.
- **Setters:** no argument leaves the date alone; arguments are coerced in order and stop at the first NaN; the
  `_setX` / `Function.apply` / `setX` frames show when a `valueOf` throws.
- **Premise corrected:** the brief says setters on an invalid Date "restart from a fixed time: `1999 0 1 1 1 1 1`". They
  do not: those numbers are the arguments the test passes. Only `setFullYear` revives an invalid Date (from 0), which we
  already did.

### Rule 3 — RegExp
- **Premise corrected:** `regexp_input_anchors` is about `\A` and `\z`, not `^` and `$`. libregexp read them as the letters
  `A` and `z`. They are now rewritten to lookarounds, unaffected by `/m`. A quantifier after either makes the regex never
  match, as in Flash.
- `split` stops at the first **empty** match, wherever it is, and the rest of the text is the last part.

### Rule 4 — XMLList put, qualified names
- A new item takes the namespace of the list's target name; for an unqualified name that is the first namespace of the
  compiler's set (`Test`, the class's own). Ordinary `XML` puts are unchanged.
- A list with no target (`x..item`) keeps none, so an appended item is detached. `x.@a[length] = v` is now a no-op.
  After an attribute put the list holds the attribute that is in the document.
- `getQualifiedClassName(instance)` and `getQualifiedSuperclassName` drop one trailing `$` from the class name; a class
  object keeps it.

### Rule 5 — Sprite, SimpleButton, GraphicsPath
- `Sprite.hitArea` stores and reads back (default null). **It does not affect hit testing**; see leads.
- `SimpleButton.trackAsMenu` defaults to DefineButton2's TrackAsMenu flag. The recompiler now emits it as a last field of
  `Avm2ButtonData`. (The value is not "set before `super()`" as the brief says; it comes from the tag.)
- `GraphicsPath.cubicCurveTo` is registered only from **SWF 13** (the golden is a SWF 12 root), with the existing
  `ctx->swf_version` gate. `GraphicsPath` is now sealed and final as in Flash: without that the call gives #1006, not #1069.

## 4. Gates

Graphics mode, single tests, 267 rows. Every status equals the CI graphics baseline `3bd8d56c4` (run `51429328803`).
The exact rows are listed in the appendix. Everything here and in section 5 was measured on `f5e4b8a4`.

| sweep | rows | result |
|---|---|---|
| Rule 1: ByteArray, Socket, URLStream, graphics, Stage, Matrix3D, describeType | 36 | 34 pass, `gradient_values_readback` ruffle_matched (= baseline), `graphics_draw_graphics_data` fails (below) |
| Rules 2, 3, 5 in `avm2/`: `date*`, `regexp_*`, `string_*`, `simplebutton_*`, `button_*`, mouse picking | 31 | 31 pass |
| Rule 4: `avm2/xml_*` | 34 | 34 pass |
| Rule 2: `from_avmplus/ecma3/Date` | 75 | 75 pass |
| Rules 1, 3, 4: `as3/ByteArray`, `as3/RegExp`, `recursion/pcre_*`, `ecma3/String` split, `e4x/XMLList` | 36 | 36 pass |
| Rule 4: `e4x/XML`, `e4x/Regress`, `e4x/Expressions` | 32 | 31 pass, `e4x/XML/setNotification` ruffle_matched (= baseline) |
| Rules 3, 4: `ecma3/String` match/replace/search, `e4x/XML/e13_4_4_3` and `_32` variants | 12 | 12 pass |
| `regression` suite, near rows | 11 | 11 pass |

- `avm2/graphics_draw_graphics_data` is one of the new failing rows and belongs to w1-avm2-transform. On
  `f5e4b8a4` its output is **byte-identical** with and without this patch; on `0d4c9e00`, where that slot has landed, it is
  `ruffle_matched` with this patch.
- `from_avmplus/ecma3/RegExp` does not exist in the mirror, so there was nothing to run.
- The rest of `ecma3/Date` (getters and constructors whose code did not change) is left to CI.

## 5. Render canary

Full standing set (`render_canary_tests.txt`), clean `f5e4b8a4` in a separate worktree against the patch, both with
`--recompile`: **286 comparisons IDENTICAL, 0 DIFFERS, 0 appeared or vanished; no trace or image status change.** I ran it in
14 chunks because the container restarted during the first attempt.

## 6. Unfinished

Nothing in the brief's scope. For the coordinator: CI in graphics mode with `categories=full`, and the no-graphics leg in
the final grading run.

## 7. New unclaimed leads

- **`Sprite.hitArea` has no effect on picking.** No golden I ran covers it. Completion: a hit-test fixture, then the pick code.
- **`Graphics.cubicCurveTo` is not version-gated.** By analogy with `GraphicsPath` it should be hidden below SWF 13; no
  golden pins it, so I left it.
- **The other `IGraphicsData` classes are still dynamic** in our runtime; `GraphicsPath` is the only one I sealed. A write to an
  unknown property on them should throw #1056.
- **`\Z` in a RegExp is still the letter `Z`.** PCRE reads it as "end, or before a final newline". No golden covers it.
- **`URLStream.endian`** uses the ByteArray row (#2007 `endian`, #2008 `type`) by analogy, without a golden.

## LOCAL ORACLE REQUESTS

None is needed to land this. Low priority, if a probe SWF is being built anyway (no fixture exists yet):
- FLASH: SWF 12, trace, 1 frame: `new URLStream().endian = "x"` and `= null`, `graphics["cubicCurveTo"]`, and
  `"ab\n".search(/ab\Z/)`.

## Appendix: gate rows

- `avm2/`, rule 1: `bytearray` `bytearray_compress` `bytearray_errors` `bytearray_serialization` `bytearray_utf16` `socket_errors` `socket_read_big` `socket_read_little` `socket_write_big` `socket_write_little` `socket_read_write_object` `urlstream_basic` `gradient_values_readback` `graphics_bad_direct_commands` `graphics_bitmap_fill` `graphics_bitmaps` `graphics_direct_commands` `graphics_draw_graphics_data` `graphics_draw_path` `graphics_draw_triangles` `graphics_gradients` `graphics_gradients_nulls` `graphics_path` `graphics_round_rects` `stage_access` `stage_display_state` `stage_properties` `stage_properties2` `stage_scale_factor` `stage_overriden_setters` `stage_displayobject_properties` `stage_invalidate` `matrix3d_compose` `matrix3d_recompose_edge_cases` `describe_type_native` `describe_type_basic`
- `avm2/`, rules 2, 3, 5: `simplebutton_added_to_stage` `simplebutton_childevents` `simplebutton_childprops` `simplebutton_constr` `simplebutton_constr_childevents` `simplebutton_constr_params` `simplebutton_mouseenabled` `simplebutton_multi_children` `simplebutton_soundtransform` `simplebutton_structure` `simplebutton_symbolclass` `button_bounds` `button_hittest` `button_nested_frame` `mouse_pick_button_mode` `mouse_pick_scroll_rect_button` `mouse_children` `stage_domain_getQualifiedDefinitionNames` `regexp_constr` `regexp_exec` `regexp_extended` `regexp_multiargs` `regexp_test` `regexp_toString` `string_split` `string_match` `string_replace` `string_search` `date` `date_parse` `date_set_time_out_of_range`
- `avm2/`, rule 4: `xml_advanced` `xml_appendchild` `xml_appendchild_swf_v21` `xml_as_attribute` `xml_attribute` `xml_attribute_name` `xml_child` `xml_children` `xml_delete` `xml_descendants` `xml_duplicate_attribute` `xml_elements` `xml_equals_namespace_check` `xml_getdescendants_qname` `xml_ignore_white` `xml_list_as_attribute` `xml_list_concat` `xml_list_ctor_errors` `xml_list_delete_clear_parent` `xml_list_enumerate` `xml_many_namespace_declarations` `xml_methods_settings` `xml_namespace` `xml_namespace_methods` `xml_namespaced_property` `xml_no_namespace` `xml_notification_bubbling` `xml_parent` `xml_set_children` `xml_set_name` `xml_settings` `xml_simple_complex_content` `xml_tostring_namespace` `xml_wildcard`
- `from_avmplus/`, rule 2: `ecma3/Date/e15_9_3_1_1` `ecma3/Date/e15_9_3_8_1` `ecma3/Date/e15_9_4_2` `ecma3/Date/e15_9_4_2_1` `ecma3/Date/e15_9_4_3` `ecma3/Date/e15_9_5` `ecma3/Date/e15_9_5_2` `ecma3/Date/e15_9_5_22_1` `ecma3/Date/e15_9_5_22_2` `ecma3/Date/e15_9_5_22_3` `ecma3/Date/e15_9_5_22_4` `ecma3/Date/e15_9_5_23_1` `ecma3/Date/e15_9_5_23_10` `ecma3/Date/e15_9_5_23_11` `ecma3/Date/e15_9_5_23_12` `ecma3/Date/e15_9_5_23_13` `ecma3/Date/e15_9_5_23_14` `ecma3/Date/e15_9_5_23_15` `ecma3/Date/e15_9_5_23_16` `ecma3/Date/e15_9_5_23_17` `ecma3/Date/e15_9_5_23_18` `ecma3/Date/e15_9_5_23_2` `ecma3/Date/e15_9_5_23_3_rt` `ecma3/Date/e15_9_5_23_4` `ecma3/Date/e15_9_5_24_1` `ecma3/Date/e15_9_5_25_1` `ecma3/Date/e15_9_5_26_1` `ecma3/Date/e15_9_5_27_1` `ecma3/Date/e15_9_5_28_1` `ecma3/Date/e15_9_5_29_1` `ecma3/Date/e15_9_5_2_1` `ecma3/Date/e15_9_5_2_2_rt` `ecma3/Date/e15_9_5_3` `ecma3/Date/e15_9_5_30_1` `ecma3/Date/e15_9_5_31_1` `ecma3/Date/e15_9_5_32_1` `ecma3/Date/e15_9_5_33_1` `ecma3/Date/e15_9_5_34_1` `ecma3/Date/e15_9_5_35_1` `ecma3/Date/e15_9_5_36_1` `ecma3/Date/e15_9_5_37_1` `ecma3/Date/e15_9_5_3_1_rt` `ecma3/Date/e15_9_5_4` `ecma3/Date/e15_9_5_42` `ecma3/Date/e15_9_5_4_1` `ecma3/Date/e15_9_5_4_2_rt` `ecma3/Date/e15_9_5_5` `ecma3/Date/e15_9_5_6` `ecma3/Date/e15_9_5_7` `ecma3/Date/e15_9_5_22_5` `ecma3/Date/e15_9_5_22_6` `ecma3/Date/e15_9_5_22_7` `ecma3/Date/e15_9_5_22_8` `ecma3/Date/e15_9_5_23_5` `ecma3/Date/e15_9_5_23_6` `ecma3/Date/e15_9_5_23_7` `ecma3/Date/e15_9_5_23_8` `ecma3/Date/e15_9_5_23_9` `ecma3/Date/e15_9_5_24_2` `ecma3/Date/e15_9_5_24_3` `ecma3/Date/e15_9_5_24_4` `ecma3/Date/e15_9_5_24_5` `ecma3/Date/e15_9_5_24_6` `ecma3/Date/e15_9_5_24_7` `ecma3/Date/e15_9_5_24_8` `ecma3/Date/e15_9_5_36_2` `ecma3/Date/e15_9_5_36_3` `ecma3/Date/e15_9_5_36_4` `ecma3/Date/e15_9_5_36_5` `ecma3/Date/e15_9_5_36_6` `ecma3/Date/e15_9_5_36_7` `ecma3/Date/e15_9_5_37_2` `ecma3/Date/e15_9_5_37_3` `ecma3/Date/e15_9_5_37_4` `ecma3/Date/e15_9_5_37_5`
- `from_avmplus/`, rules 1, 3, 4: `as3/ByteArray/ByteArray` `as3/ByteArray/ByteArrayLzma` `as3/ByteArray/ByteArrayLzmaThirdParty` `as3/ByteArray/ByteArray_bug662851_32bit` `as3/ByteArray/ByteArray_bug662851_64bit` `as3/RegExp/bug_513020` `as3/RegExp/eregress_122076` `as3/RegExp/replace` `e4x/XMLList/bug157735` `e4x/XMLList/e13_5_1` `e4x/XMLList/e13_5_2` `e4x/XMLList/e13_5_3_1` `e4x/XMLList/e13_5_4_1` `e4x/XMLList/e13_5_4_18` `e4x/XMLList/e13_5_4_2` `e4x/XMLList/e13_5_4_20` `e4x/XMLList/e13_5_4_21` `e4x/XMLList/e13_5_4_22` `e4x/XMLList/e13_5_4_3` `e4x/XMLList/e13_5_4_4` `e4x/XMLList/e13_5_4_5` `e4x/XMLList/e13_5_4_6` `e4x/XMLList/e13_5_4_7` `e4x/XMLList/e13_5_4_8` `e4x/XMLList/e13_5_4_9` `e4x/XMLList/kXMLOnlyWorksWithOneItemListsErr` `ecma3/String/esplit_001` `ecma3/String/esplit_002` `ecma3/String/esplit_003` `ecma3/String/split_407156` `ecma3/String/split_504567` `recursion/pcre_could_be_empty_branch` `recursion/pcre_find_firstassertedchar` `recursion/pcre_find_fixedlength` `recursion/pcre_is_anchored` `recursion/pcre_is_startline`
- `from_avmplus/`, rule 4: `e4x/Expressions/e11_1_1` `e4x/Expressions/e11_1_5` `e4x/Expressions/e11_2_1` `e4x/Expressions/e11_3_1` `e4x/Expressions/e11_3_2` `e4x/Expressions/e11_4_1` `e4x/Expressions/e11_5_1` `e4x/Expressions/e11_6_1` `e4x/Expressions/kXMLBadQNameErr` `e4x/Regress/b121219` `e4x/Regress/error1085` `e4x/Regress/regress-257679` `e4x/Regress/regress-263934` `e4x/Regress/regress-263935` `e4x/Regress/regress-263936` `e4x/Regress/regress-264369` `e4x/Regress/regress-271545` `e4x/Regress/regress-277650` `e4x/Regress/regress-277664` `e4x/Regress/regress-277683` `e4x/Regress/regress-277779` `e4x/Regress/regress-278112` `e4x/Regress/regress-524214` `e4x/XML/setNotification` `e4x/XML/e13_4_4_18` `e4x/XML/e13_4_4_19` `e4x/XML/e13_4_4_30` `e4x/XML/e13_4_4_33` `e4x/XML/e13_4_4_34` `e4x/XML/e13_4_4_35` `e4x/XML/e13_4_4_36` `e4x/XML/e13_4_4_4`
- `from_avmplus/`, rules 3, 4: `e4x/XML/e13_4_4_3/v10` `e4x/XML/e13_4_4_3/v21` `e4x/XML/e13_4_4_3/v9` `e4x/XML/e13_4_4_32/v10` `e4x/XML/e13_4_4_32/v9` `ecma3/String/ematch_001` `ecma3/String/ematch_002` `ecma3/String/ematch_003` `ecma3/String/ematch_004` `ecma3/String/ereplace_001` `ecma3/String/replace_439458` `ecma3/String/search`
- `regression/`: `avm2_child_simplebutton` `avm2_simplebutton_click` `avm2_reflect_trait_hooks` `avm2_graphics_runtime` `avm2_drawapi_stroke_snap` `avm2_stroke_translucent_round` `avm2_e4x_parse_bounded` `avm2_embed_bytearray` `avm2_mask_removal_script` `avm2_timeline_solid` `avm2_typed_value_ops`
