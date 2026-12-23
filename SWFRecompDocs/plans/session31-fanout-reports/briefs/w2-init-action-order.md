**When a sprite's init actions run, and goto replay into a shadow depth list (IMPLEMENTATION, M + M; 5 gnash rows with FP32 goldens).**

Read `w1-exec-order-report.md` (§4 HOLDs, §9) and `w1-rm-avm1-gnash-report.md` (HOLD table) in the session dir. The w1-exec-order prototype has landed (`99162544a`): start from it, do not re-derive it.
Rows: `from_gnash/misc-ming.all/init_action/InitActionTest`, `from_gnash/misc-swfc.all/{action_execution_order_test10,registerclass_test3,movieclip_destruction_test1}`,
`from_gnash/misc-ming.all/loop/loop_test10`. All are `ruffle_matched` today.
1. **DoInitAction.** The recompiler hoists every DoInitAction to the top of its frame (`swf.cpp`, `current_frame_init_actions`). The proposed rule: a sprite's init actions run once, when it is first
   instantiated (the clip object exists, its initialize event has not fired), or at the tag's own position if it was already placed. Test the rule against all four goldens before you build it; if it fails
   one, fit the rule to the goldens and say what changed. `registerclass_test3` and `movieclip_destruction_test1` also need the class binding to be visible only after the init action (`libItem2.__proto__` is
   MovieClip.prototype inside it), and `registerclass_test3` needs the duplicated clip to run the registered class.
2. **Risk: every AS2 class movie depends on init order** (mtasc and Flash MX 2004+ put all classes in DoInitAction). Run a real A/B of ACTUAL output over every AVM1 test whose SWF holds a DoInitAction tag
   (scan the SWFs; list the count), in graphics AND no-graphics, `--recompile`. If a Flash-golden pass is lost, the rule is wrong.
3. **`loop_test10`.** A backward goto replays Place tags. Flash replays `mc1` and `mc2` as transient clips (initialize, then unload) and still keeps `mc3`; the transient clips consume instance numbers.
   Build the replay into a shadow depth list merged at the end, replacing the two special cases (rules D and E in the report) if it subsumes them; otherwise keep them and say why.
Each half behind its own kill switch, each landable alone. Browser arms: port the same rule to the browser `#ifdef` arms or list the exact arms left out. Do not run a browser.
