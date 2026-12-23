**Exec-order residue: `ActionOrderTest3/4/5`, `PlaceAndRemove`, `extend_test`, and the goto-rewind family (M–L; diagnosis + measured prototype).**

State: scripts run as ONE list, newest place_seq first, `_root` last (`078350610`); each clip's `onEnterFrame` runs immediately before its own queued
script (`17bc522de`); a sprite's own GotoFrame opcode applies inline (`dd2f979a5`). Reports: `session30-fanout-reports/w1-exec-order-report.md`,
`browser-clip-event-order-report.md`, `browser-timeline-self-goto-report.md`, and register §1a first row.
Rows (gnash `misc-ming.all/action_order/`): `ActionOrderTest3/4/5`, `PlaceAndRemove`, `action_execution_order_extend_test`, `_test`, `_test6`; misc-swfc
`action_execution_order_test10`; `loop/loop_test6`, `loop_test7`, `loop_test10`; `displaylist_depths_test2/3`; `register_class/registerClassTest2`;
`init_action/InitActionTest`. Note `action_execution_order_test4` drifted upstream (its `output.ruffle.txt` is gone: Ruffle passes it now); read
what Ruffle changed, and `git -C /root/ruffle log 0ddd12b6a..origin/master -- core/src/display_object/movie_clip.rs core/src/frame_lifecycle.rs`.
Task:
1. Re-measure each row against its FP32 golden on origin/master, aligned per tick (trace a tick marker first). Give the first divergent event per row
   and its mechanism: clip-event merge (`onClipEvent(enterFrame)` in the same list), construct/`#initclip` position, unload timing, rewind re-construct.
2. Prototype the clip-event merge (the named next half) behind a kill switch; then the cheapest second mechanism. A/B over every AVM1 row that has
   clip events, `onEnterFrame`, `attachMovie` or ≥ 2 scripted sprites (about 174 rows by the s29 scan), comparing ACTUAL output in both modes.
3. Exact ledger, or an honest priced HOLD per row. If a mechanism costs a Flash-golden pass, it is the wrong rule.
Deliver `w1-exec-order-prototype.patch`. Name every function you touch in `swf.c`, `swf_core.c`, `tag.c`, `tag_stubs.c`, `action_queue.c`: a local
browser-ladder session may edit `tag_stubs.c`/`tag.c` placement code. List browser child_probe requests for what you change.
