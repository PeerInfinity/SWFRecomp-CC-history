# w1-avm1-names: AVM1 names with a path, and clips named like a global class

**Verdicts.** Everything is measured in Flash Player 32 on Linux (FP32), SWF 5, 6, 7, 8 and 10, 34 movies.

1. **`this.v` and `:v`: done.** "`this.v` sets nothing" is only half true. `this.v` changes a `v` that `this` has itself, and never makes one. `:v` never does anything.
   The patch follows Flash for all 104 names, read, written, deleted and declared, from the root, a clip, a function, `with`, `tellTarget` and a loaded movie.
   The five path captures (5,323 to 6,097 lines) match line for line. On clean master about 1,300 to 1,500 lines of each are not there.
2. **Clips named like a global class: done, and the premise was too narrow.** The clip hides the class in every version, not only in SWF 6, for reads, calls and `new`, for all 70 names tried.
   In SWF 5 and 6 case is ignored, so `number` hides `Number` there. A variable of the name hides it too.
3. **`loadVariables`: names with a path in the file set nothing at those paths**, in Flash and in ours. The only fault was the target "/", which works now.
4. **Text field variable: done for fields made by `createTextField`**, but for ten odd names (below). Fields placed by the timeline keep their old code; they were not captured.
5. **Two faults found on the way and fixed:** a variable deleted while its string was still in use printed garbage; `var x` on the root did not show in `for..in` over `_root`.
6. **No corpus row is lost** in the 336 rows run here.

Status: final, merged with `origin/master` `f2d065a2`. The patch is for `SWFModernRuntime/src/actionmodern/action.c` only (no recompiler change, no AVM2).

## New files

- `ruffle-tests/tests/swfs/regression/_lib/avm1_names.py`: the generator (`--fixtures <out dir> <capture dir>` writes the rows).
- 16 fixtures in `ruffle-tests/tests/swfs/regression/`: `avm1_names_path_v5`, `_v6`, `_v7` (each with `child.swf`), `avm1_names_more_v5`, `_v6`, `_v8`, `avm1_names_lower_v5`, `_v6`, `_v8`,
  `avm1_names_exact_v6`, `_v8`, `avm1_names_var_v5`, `_v6`, `_v8`, `avm1_names_load_v8` (with `one.txt`, `two.txt`), `avm1_names_field_v8`. All goldens are FP32 traces.

They total 3.3 MB. Rows for them are at the end of `regression/README.md`; the rules are in the last entry of `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`.
Both files are outside the patch command of the brief: take them from the branch (`git diff origin/master -- ruffle-tests/tests/swfs/regression/README.md ruffle-tests/policy`).

## The rules

A name is split at its right-most `:` or `.` into a target and a variable.

1. **Read, write, delete, `var` on a timeline:** the scopes are asked from the innermost to the outermost: with-objects, function locals, target clip, `_global`.
   Each resolves the whole target from itself; `this` is a keyword as the first element. The first whose target has the variable is used. For a write or a delete it must be the target's own variable, not an inherited one.
   A write does not take the one `_global` leads to.
2. **Write only, when none has it:** the variable is made on the target as the target clip alone resolves it, or else as `_global` does (`Math.v`). `this` is a plain name here, which no clip has.
3. **`this` in rule 1** is the function's own `this` in the function's scopes. In the scopes of the target clip and `_global` it is, from SWF 6 on, the clip the code belongs to; in SWF 5 the function's everywhere.
4. `:v`, `.v`, `./v`, `a:::v` and an empty name read undefined and write nothing. `var` in a function stores the name as it is.
5. The line "Parameters of primitive types are no longer coerced" comes once for each scope whose walk meets a primitive value, and from SWF 7 once more for each if a read finds nothing.
6. A clip's own children come before `_global`. Another clip's code does not see them and gets the class. After `delete _global.Number` the bare name is undefined.
   A call or `new` on a name that leads to a clip gives undefined. `delete number` with a clip or field `number` deletes the class and gives true; the clip stays.
7. **Variable of a `createTextField` field:** `this` is a plain name; `:v` and `.v` are the field's own clip; a path to a clip starts at that clip; an object is looked for from the root only.

Rules 1, 2 and 5 were corrected by `avm1/get_variable_in_scope`, whose golden is an FP32 capture; the probes alone did not separate them.

## Before and after

Same box, `--mode=graphics`. "Before" is clean `origin/master` `0a73f053`. The number is of golden lines that do not match by position, so one line too many or too few shifts the rest of the file.

| Row | Before | After |
|---|---|---|
| `avm1_names_path_v5` / `_v6` / `_v7` | fail, 5,244 / 5,876 / 6,007 | pass |
| `avm1_names_more_v5` / `_v6` / `_v8` | fail, 233 / 235 / 243 | pass |
| `avm1_names_lower_v5` / `_v6` / `_v8` | fail, 213 / 242 / 286 | pass |
| `avm1_names_exact_v6` / `_v8` | fail, 242 / 245 | pass |
| `avm1_names_var_v5` / `_v6` / `_v8` | fail, 21 / 21 / 4 | pass |
| `avm1_names_load_v8` | fail, 1 | pass |
| `avm1_names_field_v8` | fail, 107 | pass |

The full captures, of which the fixtures are the kept part: path and load match whole in every version, var in SWF 6, 8 and 10. One or two lines are left in var v5 and v7, lower and exact; 5 or 6 in `more` from SWF 6 on,
more in `more` v5 (`addProperty` shifts the count). In field the ten odd names are left. All of these are in the table "Not matched".

**Corpus and regression rows, before against after:**

| Set | Rows | Result |
|---|---|---|
| Rows that touch names, paths, scopes, deletes, `with` or field variables: 89 `avm1`, 53 `from_gnash`, 45 `regression` | 187 | same verdict on every row; the two that do not pass (`avm1/globals_monkeypatch`, fails; `avm1/global_proto_decls_delete`, matches Ruffle's file) are the same as before |
| AVM1 rows whose movie uses both `for..in` and `var` (because of the change to `var` on the root) | 149 | 147 pass; 2 match Ruffle's file, and clean master gives the same output for them. Run while the last small edits were made; rows that pass were not run on clean master |

Among them are all the ones the brief names: `avm1/target_path`, `target_paths/*`, `path_string`, gnash `targetPath`, `with`. Two rows were lost for a while and corrected the rules:
`avm1/get_variable_in_scope` (rules 1, 2, 5) and gnash `getvariable-v5` to `-v8` (`_level0` counts only as the first name of a path or after a `/`).

**After the last merge of `origin/master` (`f2d065a2`):** the 16 fixtures and 44 of the rows above were run again: all pass but `globals_monkeypatch`, as before. The sibling's `avm1_mouse_*` rows are among them and pass.

**No-graphics mode** (before the last small edit and the merge): the 16 fixtures and nine headline rows pass.

**Render canary:** 14 AVM1 members with text, fields, buttons and timelines, 32 pictures, before and after: all identical. The rest of the list was not run; no drawing code was touched.
Not run: the browser build, and the full suites.

## Expected-flip ledger

- **Trace, new and passing:** the 16 `regression/avm1_names_*` rows above.
- **Trace, fail to pass:** none seen. **Pass to fail:** none expected.
- **Pixels:** none expected.
- Grading: `categories=all` is enough. No code for no-graphics alone was touched.

## Not matched, and what would finish it

Each is left out of the fixtures by `left_out` in the generator; the full captures hold the lines.

| What | Flash | Ours | To finish |
|---|---|---|---|
| `super` in a method called on a clip | an object | the clip | give `super` of a clip an object of its own in `actionGetVariableImpl`; one capture of what its members are |
| `list.length = "N"`, `arguments.length = "N"` | keeps the string | 0 | store a non-number `length` as a plain property of the array |
| `tellTarget` + call by name: `this` in the function | the clip of the code (`self`, SWF 6 on), `_level0` for `../:self` (SWF 5) | the target or the wrong one | set `this` in `actionCallFunctionImpl` as `namePathThis` does |
| `new Made` under `tellTarget`, SWF 6 | the clip's constructor | undefined | the same place in `actionNewObjectImpl`; one line |
| second `delete flash` (SWF 5 and 7), `delete function` (SWF 5) | true | false | no rule seen in three lines; not worth more |
| `this` after `delete undefined.x`, SWF 5 | undefined | the clip | the same |
| `addProperty` in SWF 5 | absent | works | a version gate on `Object.prototype.addProperty`; check the presence probes first |
| field variable `::v`, `.:v`, `../v`, `this._parent.v`, `this/..:v`, `v.`, `v:` | the root's `v` | nothing | `tfMadeVarTarget`: fall back to the root for these; no movie is known to use them |
| field variable `...v` on the root; the primitive line for `v.v`, `v:v` | nothing; two lines | the root's `v`; none | the same |

## Unclaimed leads

- **Fields placed by the timeline** with a path as their variable (`tfVarWalkClipPath`) may follow rule 7 too. Needs a capture of placed fields with the names of `avm1_names_field`.
- **SWF 4** keeps its old code: nothing was captured below SWF 5.
- `globalNameIsClip` looks a name up once more for each call of a global function. Speed was not measured.

## LOCAL ORACLE REQUESTS

none. All 34 captures asked for have come and were used.
