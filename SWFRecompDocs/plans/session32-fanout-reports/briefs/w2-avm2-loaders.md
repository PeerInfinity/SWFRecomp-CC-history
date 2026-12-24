**AVM1 children under an AVM2 parent: when their scripts run, and when they stop (IMPLEMENTATION).**

Continue `w1-avm2-loaders-report.md` (step 1 is on master as `3b6a705a8`). Step 2 is `w1-avm2-loaders-step2.patch`: +2 (`from_shumway/avm1movie`, `mixed_avm/avm2_loads_avm1_events`), but it loses `mixed_avm/avm2_loads_avm1`, `_v9`, `_v10`.

1. **The captures decide** (`wave-1-captures/README.md` 11 and 12). The goldens of `_v9` and `_v10` are Windows Flash (3 runs each), so they must keep passing. `avm2_loads_avm1`: both platforms print `Load complete!` and the four lines around it BEFORE `hello from avm1!`, so that golden's order is not Flash's; its last line needs a mouse
   click, which the oracle cannot send. Find the rule for LocalConnection that delivers in `_v9` and `_v10` (the child connects in its frame-1 script, after the parent has sent) and still gives `level: "error"` in the section of `avm2/localconnection` that sends before the listener connects. What differs between them: the tick, the VM of the listener, the domain?
   On Linux Flash line 8 is unstable, so look for a queue or a race, not for a new API rule.
2. `wave-1-captures/order.lnx.txt` (probe `w1-avm2-loaders-probes/order`, cut at the time limit): read it against the cells that no golden decides (section 1 of the report). Say which cells it settles and change ours where it differs. The four frame rates show that the delay is counted in ticks.
3. An unloaded AVM1 child runs for ever (`loader_drop_content` never unloads the AVM1 level). Find what the captures say about it; if nothing, write the probe.
4. Only if it stays M: `mixed_avm/avm1_loads_avm2` (section 4 of the report, the host switch).

If `avm2_loads_avm1` ends up in Flash's order, hand over a golden for `flash_fixes`, with the lines that no capture covers named. Gate: the 132 rows of the report. `categories=full`.
