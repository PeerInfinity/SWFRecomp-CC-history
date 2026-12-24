**AVM1 rules captured in Flash Player 32 on 2026-12-24, to compare and land (IMPLEMENTATION, S each).**

Sources, SWFs and answers are in `pre-launch-oracles/` (README: what each one settles). For each: run the SWF in our build, diff with the `.lnx.txt`, fix the differences as rules, and add the capture as a `regression/` fixture.

1. `avm1_hittest_strokes` (298 lines): `hitTest(x, y, true)` moves the point to a whole pixel, a half to the even one, for strokes and timeline shapes as well as for fills. Widths 0 to 60, straight, slanted, curved, closed, filled, at three positions. `avm1/movieclip_hittest_shapeflag` and the `avm1_hittest_*` fixtures must hold.
2. `avm1_pen_rounding`: pen coordinates are truncated toward zero (we already do that; do NOT copy the AVM2 rule). Check the other lines: curve control points in the bounds, and how a line's width enters them (9.33 px gives 4.5 px on each side).
3. `avm1_button_rewind/{over,two,named,hitonly}` with their controls: a rewind over a surviving button takes one instance number for an unnamed button and one per unnamed child of its UP state. Today's rule (`ng_rewind_take_instance_number`, `tag.c`) assumed a fixed +2.
4. `avm1_button_members/sv{6,7,8,9}`: the four SWF 8 members of a button below and from SWF 8, bad values, `delete`, the order of `for..in`, and `tabIndex = "bad"` (-2147483648). The version table is `avm1MinSwf*` in `action.c` (`session31-fanout-reports/w2-version-gating-land-report.md`).
5. A lead from `w3-oracle-followups`: the no-graphics build runs a two-frame looping movie at double rate (2N - 1 frame scripts in N ticks; graphics is right). The wrap out of frame 2 goes through `ng_runPendingRootGoto` in the same tick (`swf_core.c`). Fix it with a fixture; the coordinator then runs the no-graphics leg.

Gate: every AVM1 `hittest*`, button, `goto`/`loop` and drawing row, the rewind and version-gating fixtures, both modes. Report, with a request, any line you believe Flash prints for another reason. A sibling (`w1-global-builders`) edits native-object enumeration: keep to button members.
