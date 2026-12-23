# w2-version-gating-land: hide AVM1 native members below their SWF version (IMPLEMENTATION)

Start from `w1-version-gating-prototype.patch` and its report. FP32 answered every open question: read
`w1-local-oracles/w1-version-gating/VERDICTS.md` and the captures beside it. They overrule the prototype where they differ.

1. Land the `min_swf` column. Correct the "coded as 9" group with the measured 9 / 10 split; do not gate at 9 the three members that are still undefined at v10.
2. Instance accessors on clips and TextFields below SWF8 (the old HOLD): `mc.blendMode` and friends read undefined, and a write makes a plain property
   (`opaqueBackground = "W"` reads back `W`).
3. The hide-bit rules in `observers.v5/v6/v7`: partial clears, the inherited write that opens the prototype slot, `sharpness` own, instance `_listeners`.
4. The two presence residues: `MovieClip.prototype.useHandCursor`, `XMLNode.prototype.nodeValue`.
5. SWF5 states (165 members): price it; land it only if the 0-loss gate holds on every gnash v5 row including `__<variant>` rows.
6. `"" + obj` with no visible `toString` is the empty string at SWF5/6 (report lead 4). Check SWF7+ against `observers.v7/v8` before changing it there.
7. `varToDouble` on strings (report lead 1): audit callers; fix the nondeterministic read.

NOT yours: the thin secondary `_global` for other-version child movies (about 330 members). Price it in one paragraph.

A lazy installer from w1-avm1-lazy-proto must call `avm1MinSwfTagObject` after it creates members: check every one that landed.
Regression fixture: turn `observers.v6`/`v7` into `regression/` tests with the FP32 captures as goldens (state which lines still differ, if any).
Gate: the report's 190 + 75 rows, 0 losses. Expect 0 corpus flips; the measure is member counts against FP32.

State: w1-avm1-lazy-proto landed as `a6c2271e3` (report in the session dir; its core is `lazyProtoDefine`, `nativeCtorInit`, `nativeConstruct`, `actionOnButtonPlaced`, and its section 8 and lead list name what it left). The prototype
patch predates it and eleven other landings: rebase by hand, and check every claim against the current code. Its fixtures are in `/root/history/.../session31-fanout-reports/w1-version-gating-fixtures/` (the SWFs may need rebuilding with
`mk_gating_probe.py`; check SHA256SUMS).
Extra, if time allows (both small, both from the lazy-proto report): Error.prototype own slots (merge the two Error constructors the way `Object` was merged, guard gnash `Error-v*`), and the
`Button.prototype` `on*` placeholders that Flash does not have (guard `ButtonEventsTest`).
Siblings in `action.c` right now: w2-avm1-rows and w2-avm1-text (see SIBLING_FILE_MAP.md).
