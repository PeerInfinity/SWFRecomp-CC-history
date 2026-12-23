**The AVM1/gnash `ruffle_matched` pool: Function-v5 + B6, array B20a, Inheritance B17, depth ranges, button duplication, ASnative table (M–L; diagnosis + measured prototypes).**

Baseline list: `s31-baseline-trace-rm.txt` (session dir). The previous per-row price table, with owners, is
`session30-fanout-reports/w1-rm-avm1-gnash-report.md` (§Rows and §HOLD); start from it and attack its prices.
Ranked targets; prototype as many as measure clean, each as its own section with its own rule and ledger:
1. **`Function-v5`** = SWF5 `new` sets no `__constructor__` (S, about 10 `new` sites, so introduce ONE helper) **+ B6** (SWF5
   visibility of Function / Function.prototype members, M). B6 also owns `toString_valueOf-v5`. Land them together or not at all.
2. **B20a `array-v5..v8`** (4 rows, 3 rules): `c[2.2]` length at SWF < 7; `addProperty('3')` on an array extends `length`; for..in order of a
   fake array after a native `sort`. The s30 ARRAY for..in rewrite (`w2-array-forin-proto`) changed that arm: re-measure first.
3. **B17 `Inheritance-v6..v8`** (super re-resolution through the receiver's live chain, M–L).
4. **`displaylist_depths_test`** (3 lines, 3 depth ranges, M) and **`duplicate_movie_clip_test`** (button clone, M).
5. **ASnative id table beyond 900/901** (`ASnative-v5..v8`; class 103 Date by id is the bulk; generate it from gnash `getNative`
   calls plus our existing stubs, L). Its goldens are Windows FP32; say which lines are platform-only.
6. Then `callFunction_test`, `path_format_test`, `levels`, `registerclass_test3`, `movieclip_destruction_test1`, `replace_buttons1test`,
   `Transform-v8`, `BitmapData-v8`: re-price; prototype only S.
Classify by OWNER mechanism, not symptom: s30 found two buckets priced M under the wrong label that were S.
Per-version `<test>__fpNN` rows are not targets (the player-version knob is DEFERRED), but they are part of your 0-loss gate.
Deliver `w1-rm-avm1-gnash-prototype.patch`. Siblings: w1-avm1-lazy-proto is the sole owner of `setupNativeFuncOwnProps` and the
generated native table; w1-exec-order owns frame loops and `action_queue.c`; w1-version-gating owns SWF-version masks on native members.
