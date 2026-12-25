**AVM1: a goto inside `onEnterFrame`, and the order of `onEnterFrame` after a load (IMPLEMENTATION).**

Two probes with Flash Player 32 goldens, both failing in every build: session 33 `browser-loaded-clicks/open-probes/enterframe_handler_goto/` and `loaded_holder_enterframe_order/` (generators `make_handler_goto_probe.py`, `make_handler_order_probe.py` beside them; report section 5, points 2 and 3).
1. A goto inside `onEnterFrame` runs the root's queued script inside the handler, and `clip.onEnterFrame = undefined` then has no effect. In Flash the script runs later. Any clip.
2. After a load, the holder `h` runs its `onEnterFrame` before a clip that was made later: a load makes the clip the newest. We keep the creation order.
Read `w1-trace-small-report.md` first: it settled when a goto from `_root.onEnterFrame` takes effect (`regression/avm1_root_goto_enterframe` and the `nav_past_end` rows). Its probes and their Flash output are in `w1-trace-small-oracle/` and `wave-1-captures/w1-trace-small/`; use them as held-out rows. Also check there that `_root.gotoAndStop("label")` behaves like the number.
Both probes become `regression/` fixtures. Every order-sensitive row is in the gate: gnash `action_order`, `avm1/*order*`, `*enterframe*`, `*goto*`, with their `__fpN` rows, in both modes. `swf.c` and `swf_core.c` hold near-copies: change both.
Do not touch timers.
Sibling: `w2-loaded-spawn` (clones and attached clips in a loaded movie).
