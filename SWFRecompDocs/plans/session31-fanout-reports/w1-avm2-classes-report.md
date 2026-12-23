# s31 w1-avm2-classes — AVM2 value classes: enum strings, Date, RegExp, XMLList put, Sprite/SimpleButton/Stage

Slot `w1-avm2-classes`, wave 1 (IMPLEMENTATION). Box: SETUP_STATUS all OK (apt, Pillow, Dawn).
Base: `origin/master` `f5e4b8a4`. Corpus: Ruffle `3e5914c74`.

**Verdict: GO on all five rules. All 13 headline rows go from `output_mismatch` to `pass`, exact against the FP32 goldens.
No gate row changed status. @CANARY_SHORT@**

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
I measured graphics mode only; no-graphics is expected to match (no mode-specific code is touched) but was not run.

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

Graphics mode, single tests, 2 at a time. Each status was compared with the committed CI baseline
(`_results/results_graphics.json`).

| sweep | rows | result |
|---|---|---|
| Rule 1: ByteArray, Socket, URLStream, graphics, Stage, Matrix3D, describeType | 36 | 34 pass, `gradient_values_readback` ruffle_matched (= baseline), `graphics_draw_graphics_data` fails (below) |
| Rules 2, 3, 5 in `avm2/`: `date*`, `regexp_*`, `string_*`, `simplebutton_*`, `button_*`, mouse picking | 31 | 31 pass |
| Rule 4: `avm2/xml_*` | 34 | 34 pass |
| Rule 2: `from_avmplus/ecma3/Date` | @DATE_N@ | all pass |
| Rules 1, 3, 4: `as3/ByteArray`, `as3/RegExp`, `recursion/pcre_*`, `ecma3/String` split, `e4x/XMLList` | 36 | 36 pass |
| Rule 4: `e4x/XML`, `e4x/Regress`, `e4x/Expressions` | 32 | 31 pass, `e4x/XML/setNotification` ruffle_matched (= baseline) |
| Rules 3, 4: `ecma3/String` match/replace/search, `e4x/XML/e13_4_4_3` and `_32` variants | @A4_N@ | @A4_R@ |
| `regression` suite, near rows | 11 | 11 pass |

- `avm2/graphics_draw_graphics_data` is one of the new failing rows and belongs to w1-avm2-transform. Its output is
  **byte-identical** on clean master and with this patch.
- `from_avmplus/ecma3/RegExp` does not exist in the mirror, so there was nothing to run.
- The rest of `ecma3/Date` (getters and constructors whose code did not change) is left to CI.

## 5. Render canary

@CANARY@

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
