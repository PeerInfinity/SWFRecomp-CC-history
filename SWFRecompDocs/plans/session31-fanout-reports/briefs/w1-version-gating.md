**FP32 version value-gating of AVM1 native members (M–L; diagnosis + measured prototype).**

FP32 fact (s30 `w2-native-table-land-report.md` §4 and L1): below its introduction SWF version, a native member is PRESENT but reads
`undefined` and is writable. We model it as absent or hidden. Data already captured, per SWF version:
`session30-fanout-reports/w1-local-oracles/w1-native-table/global_proto_decls{,_delete}.v{5,6,7,8}.lnx.txt`,
`…/w2-native-table-land/v{5,6,7,8}.*`, `…/w2b-native-residues/v{5,6,8}.*`, and the corpus `globals_swf5/6/7` rows (their toml and SWFs
drifted upstream this month: re-read them).
Task:
1. From the dumps, derive for every (class, member) the value state at v5/v6/v7/v8 (absent / present-undefined / live). Write a generator that
   emits a `min_swf` column next to the existing generated table (`scripts/gen_avm1_native_table.py`), not hand edits.
2. Decide what each observer sees at a version below min: get, `typeof`, `in`/`hasOwnProperty`, for..in, call, set-then-get, delete, SWF7 child
   under SWF6 root. Where the dumps do not say, write ONE compact FP32 probe (ship the SWFs and the generator under LOCAL ORACLE REQUESTS).
   Also open from s30: does ANY SetMember on a version-hidden member clear its hide bits (lead 1 of `w2-rm-avm1-gnash-land-report.md`)?
3. Prototype behind a kill switch and measure: decls rows line-counts, gnash `*-v5/-v6` rows, `globals_swf*`, regression `avm1_native*`.
   Today's hide-flag consumers must keep passing. State whether games at SWF 6/7 can observe the change (a member we expose today that Flash
   gates is a compatibility risk either way: list the members).
Deliver `w1-version-gating-prototype.patch`. **Do not edit `setupNativeFuncOwnProps` bodies** (sibling w1-avm1-lazy-proto owns them this
wave): put your column and its lookup in new functions, and name every call site, so the coordinator can stack the two.
