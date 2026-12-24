**Native objects under `_global` that are still stubs: `avm1/global_proto_decls`, `global_proto_decls_delete`, `global_instance_decls`, gnash `argstest-v6`, `-v7`, `-v8` (DIAGNOSIS with a prototype).**

Six bare rows enumerate the built-in classes. What is left after s30 and s31 is mostly about 330 members of the secondary `_global` objects. Verdict of `session31-fanout-reports/w2-version-gating-land-report.md` §7 and §8: adding names to the stub list is the wrong shape; the sound fix makes the enumeration run the same builders as
`ensureGlobalInit`, and the danger is identity (two different objects for the same class, or a builder that runs too early and changes what a game sees). Read those sections, the generated table (`scripts/gen_avm1_native_table.py`) and `native_objects*` first.

1. Diff the six rows by content; count the differing lines per cause (missing member, wrong attribute, wrong order, wrong type, functions as `__proto__`, host time zone, other). `global_instance_decls` has one line that depends on the recording's time zone (GMT+0200): name it.
2. Prototype the builder approach for the class with the most missing members, measure the lines it removes and the start-up cost (time and heap) of a movie that never touches it. It must stay lazy.
3. If it holds, extend it to the others and deliver the patch as `w1-global-builders-prototype.patch` with an identity test: for every class, the object found by enumeration, by name, by `new X().__proto__.constructor` and by a method borrowed from it is the same one.
4. Say per row whether it can flip, and what keeps it from flipping.

Gate for the prototype: the version-gating fixtures of `regression/`, `avm1/native_objects*`, `avm1/globals*`, all of gnash `actionscript.all`, and ten ordinary AVM1 movies; both modes. A sibling (`w1-avm1-captured-rules`) edits button members: leave those to it.
