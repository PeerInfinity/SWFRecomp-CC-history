**AVM2 value classes: enum-string validation, Date parsing, RegExp, XMLList put, Sprite/SimpleButton/Stage properties (M; IMPLEMENTATION in wave 1).**

You deliver a LANDABLE patch: follow the **Wave-2 additional rules** in `BRIEFS_COMMON.md` too; deliver `w1-avm2-classes.patch`.

Failing rows, all `avm2/`, all goldens FP32-exact (`wave1-new-failing.txt`). Independent rules; land each that measures clean:
1. **`enum_string_values`** (558 lines) + `graphics_data_properties` + `stage_align_scale_mode`: every enum-string setter's accepted list, case rules, null/undefined rule
   and the parameter name in #2008 ("Parameter type must be one of the accepted values"). Build ONE table from the goldens; do not patch cases one by one.
2. `date_parse_formats` (`2006/4/15`, `04/18/06` → 1906, `Apr/19/06`, …) and `date_invalid` (setters on an invalid Date restart from a fixed time: `1999 0 1 1 1 1 1`).
   avmplus `DateClass`/`Date.cpp` is the reference for the parser. Keep every `from_avmplus/ecma3/Date/*` row.
3. `regexp_input_anchors` (Flash's `^`/`$` rules on some inputs) and `regexp_split_empty_match` (no trailing `""`). Keep `from_avmplus/ecma3/RegExp/*` and `as3/RegExp/*`.
4. `xml_list_put` (a value put through a list gets the target's namespace), `get_qualified_class_name` / `get_qualified_super_class_name` (drifted: the trailing `$` is dropped).
5. `sprite_properties` (`hitArea`), `simplebutton_properties` (`trackAsMenu` set before `super()`), `graphics_path_swf_12` (`cubicCurveTo` is hidden below SWF 12: #1069;
   there is a version-gate mechanism for new API surface: use it).
A passing row in the same family is a gate: name the set per rule, including the from_avmplus suites the rule touches (`categories=full` rows). Recompiler emission changes need
`--recompile` and a rebuilt recompiler. Siblings: w1-avm2-transform owns matrix/scale/rotation storage and `drawGraphicsData`; w1-avm2-lifecycle owns goto/loader.
