**Target paths against new Flash captures, `setProperty` targets, and `ASnative` wrappers (IMPLEMENTATION).**

Read `w1-avm1-target-paths-report.md` first (on master as `a3b285c0c`).

1. FP32 captures of its two probes: `wave-1-captures/path_probe_swf6.lnx.txt` (28 paths) and `scale_probe_swf4.lnx.txt` (rotations, scales, which SWF 4 strings are numbers). Build the probes with `w1-avm1-target-paths-probes/make_probes.py`, print ours beside each, sort the differences into rules, fix them, and make both fixtures. Hold some paths out of each rule.
2. `actionSetProperty` resolves its target with `getMovieClipByTarget` and `getMovieClipByRelativeName`, not with the resolver of `getProperty`: `a/child` and `a:child` probably do not reach a clip. Measure, then use one resolver.
3. FP32 prints `Parameters of primitive types are no longer coerced...` on `eval` paths too. Four passing rows (`getvariable-v6` to `-v8`, `path_format_test`) have goldens without that line, recorded without warnings. Work out when FP32 prints it (debug player setting or not), and say what a golden fix would need. Lose no passing row.
4. `avm1/asnative_instrument`: about 30 player-global wrappers would have to look `ASnative` up when they are called (`w1-platform-rows-report.md`, A7). `Camera.get()` and `Microphone.get()` return an object in its golden, so the row needs a Linux golden too: check whether a capture exists in `session28-fanout-reports/trace-provenance/`. Implement only if the row can then pass.
5. `avm1/external_interface_monkeypatch` and `avm1/globals_monkeypatch` (`output_mismatch`): sort the lines by cause; fix what is a rule.

A local session is porting the BROWSER arms of `resolveSlashPathToMCImpl`, `actionGetVariableImpl` and `actionSetVariable`: do not touch code under a browser-only `#ifdef`, and list every line range you edit in those functions.
