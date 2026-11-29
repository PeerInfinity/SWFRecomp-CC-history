**Hidden Flash gaps behind `ruffle_matched` (gnash bucket): triage by mechanism, then prototype the cheapest (M).**

The local `trace-provenance` session proved (`session28-fanout-reports/trace-provenance.md`, table A; archive under
`trace-provenance/`) that **212 of the 259 `ruffle_matched` rows have a golden that real Flash Player 32 prints**: they
"pass" only because our output matches Ruffle's own (wrong) output. Under the maintainer's ruling (Flash over Ruffle) they are
real gaps, and `ruffle_matched → pass` on any of them is a real Flash gain. Your scope: every table-A row under `from_gnash/` (105 rows; 15 within 3 lines). Many are 4 SWF-version siblings of one test (`-v5..-v8`): work them as families.

Task:
1. For each row: our diff vs the graded `output.txt` (run it; `ours_diff_count` in table A is a line-index count, not a
   content diff), and a one-line mechanism. Check dispositions first (ACCEPTED_DIFFS, RvF, COMPAT_TWEAKS,
   FLASH_BUGS_REPLICATED, ignore lists): an entry that says "Flash UB / platform" may still be right (table A marks
   "Windows FP32" rows, where Linux Flash differs: those are soft) — but an entry written on the belief that the golden
   was Ruffle-made is now stale; say so by name.
2. Bucket the rows BY OWNER MECHANISM (not by symptom; memory rule), price each bucket (rows it flips, size S/M/L),
   and name the NO-GOs with their completion mechanism.
3. Prototype the cheapest real mechanisms (aim: the S buckets), measured on every row of the bucket in graphics mode
   (and no-graphics for AVM1 runtime code), plus the suite-local regression gate. Deliver as `w1b-rm-gnash-prototype.patch`.
4. Rows that need a fresh Flash run (a probe of a mechanism, a platform question) go under LOCAL ORACLE REQUESTS with a
   built SWF.
The table-A rows that other s28 slots already own: `place_object_test*`/`path_format_test` (w2-occupied-depth),
`action_order/*`/`test10`/`test12` (§27.4 interleave NO-GO + w1-test12-enterframe), `movieclip_hittest_shapeflag`
(w2-hittest-shape-stale), `acid-*` images (w1-acid-flash): list them, don't work them.
