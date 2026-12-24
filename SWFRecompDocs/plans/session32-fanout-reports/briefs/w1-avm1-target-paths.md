**AVM1 target paths and SWF 4 `setProperty`: `avm1/target_paths/swf5`, `swf6` and `avm1/set_property_values/swf4` (IMPLEMENTATION, L).**

All three goldens are Flash. s28 priced `target_paths` at "L, NO-GO": about 84 real lines per row (654 by line index), of which 36 are messages the debug player prints ("Parameters of primitive types are no longer coerced...") and the rest are `eval` and `_x` on slash and dot paths that
end on a variable (`a/../a.root_var` is undefined in Flash). Since then the path resolver was reworked twice, so re-measure first.

1. Diff the rows by content, not by index, and write down Flash's path grammar as a table: which separators, `..`, `_parent`, `_root`, `_levelN`, trailing slash, colon and variable names each opcode accepts, per SWF version. The test covers it systematically; a rule must explain every line it touches.
2. Implement it in the resolver (`resolveSlashPathToMCImpl`, `actionGetVariableImpl`, `actionSetVariable`, `actionGetMember` on clips, `action.c`). A local session is porting the BROWSER arms of the same functions: change the shared rule, leave `#ifdef` structure alone, and list the functions you touched.
3. The 36 debug lines: find what triggers each one. If the trigger is one condition, print it under the switch the runtime already uses for debug-player warnings (`log_warnings` / `Warning:` lines); do not print it in any other test.
4. `set_property_values/swf4`: SWF 4 `setProperty` with strings such as `"10x"`, 16.16 `_xscale` quantisation, and warning lines. The ruling is to match Flash; the "store 0" trade was declined, do not re-price it. Read `NO_GO_REGISTER.md` §1a first. Do this after `target_paths`.

Gate: every AVM1 row with `path`, `target`, `eval`, `tell_target`, `set_property`, `get_property`, `slash` or `level` in its name, gnash `misc-swfc.all`, `misc-swfmill.all`, `actionscript.all/MovieClip-*` and `targetPath-*`, and the matching fixtures; both modes. AVM1 path lookup is hot in games:
keep the fast paths, and say what a plain variable read costs before and after.
