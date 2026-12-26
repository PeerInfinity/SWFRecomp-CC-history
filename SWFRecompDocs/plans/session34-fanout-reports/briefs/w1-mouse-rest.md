**The AVM1 mouse cases nobody had captured (IMPLEMENTATION, traces).**

`w7-event-order` (session 33) settled what hides what for clips and left two leads. Both are captured now: `session34-fanout-reports/pre-launch-oracles/mouse/` (three movies, each at SWF 6, 7, 8 and 10; two runs each; `README.md` there says how the versions and runs compare).

1. `buttons_*`: two overlapping buttons that both have methods, buttons with `on()` under and over them, and against clips. Our build prints more than Flash: a button's methods ask only its own hit area, not whether something covers it (`actionDispatchMCRoll`, `is_button_mc`, `tag.c`). There is a special case in the last pair: a button WITHOUT actions or methods over one with methods.
2. `enabled_*`: `enabled = false` on clips with clip events, with methods, with both, and on buttons; alone and over a clip with methods; switched off by the clip's own press or roll handler; a parent or a child switched off.
3. `menus_*`: `trackAsMenu` together with `enabled = false`, the mouse button held and dragged across.

Match every line in both graded modes, then make fixtures of them (`regression/avm1_mouse_buttons`, `_enabled`, `_menus_off`; more than one version only where Flash differs between versions). No existing mouse row may be lost: run every row with an `input.json`.
**The browser's live input path** (`swf.c`, the arms without `OFFSCREEN_RENDER`) must get the same rule: buttons are looked at once a frame there. If you can install emcc, link it; the coordinator plays your fixtures in a real browser. `w1-button-events` changes WHEN a button acts in that path: keep the pick (who is hit) in shared functions and leave the timing to it.
Files: `action.c` (`actionMousePick`, `takesMouse`, `actionDispatchMC*`), `tag.c` (`clip_mouse_events`, button state).
