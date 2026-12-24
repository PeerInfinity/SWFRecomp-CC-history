**Instances made by native constructors, and children of the other version group (IMPLEMENTATION).**

Wave 1 (`w1-global-builders-report.md`) rebuilt the native tables; its patch is on master, or is `w1-global-builders-prototype.patch` in the session dir if `git log` does not show it (then start from it and say so).

1. `avm1/global_instance_decls` (65 lines): the eleven one-constructor rules listed in section 4 of that report. Expected: a pass.
2. The same rules in gnash `argstest-v6`, `-v7`, `-v8`: count what is left and say which lines are a host difference.
3. A child movie of the other version group, against the FP32 captures `wave-1-captures/gb_*.lnx.txt` (`ours.txt` of each fixture in `w1-global-builders-fixtures/` is our output; dates differ by time zone only): a text field is an instance of the child's own `TextField`; `NetStream.time` is 0;
   `extTextField` is found; `System.Product` is NOT the root's object. Make the captures `regression/` fixtures once they match.
4. The first `new Color` overwrites a script's own `Color.prototype.getRGB`. Fix it without breaking lazy installation.
5. `avm1/global_proto_decls_delete`: `wave-1-captures/proto_decls_delete.lnx.txt` equals the golden except for the place of `System.capabilities.manufacturer`. Say exactly which lines of ours differ from the CAPTURE. If none do, hand over the golden fix.

Gate: the 391 rows of the wave 1 report, both modes. Include the instruction count of `avm1/as2_oop` before and after: start-up must not get slower again.
