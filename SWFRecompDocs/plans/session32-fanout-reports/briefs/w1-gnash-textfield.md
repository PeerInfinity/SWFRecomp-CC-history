**The 15 gnash `TextField-v6`, `-v7`, `-v8` rows: about six causes, all known by line (IMPLEMENTATION).**

`from_gnash/actionscript.all/TextField-v6..v8` and their per-version variants are `ruffle_matched`, 9 to 13 lines each, and their goldens are Flash. The table of what is left, with our output next to Flash's, is
`session31-fanout-reports/w3-local-oracles/textfield-delete/README.md`: a soft reference to a removed or re-created field (`typeof` `object` against `movieclip`), bounds that are undefined after a huge resize,
`replaceSel` on a stale range (two places), `_root._parent = x` dropped, the width with `autoSize = "center"` (60 against 63), and `textWidth` after `_width` is reduced (9 against 10, SWF 8 only).
Line numbers there are lines of gnash's `TextField.as` (`https://git.savannah.gnu.org/cgit/gnash.git`, or read the disassembly if you cannot fetch it).

1. Confirm the table on your box first, for the bare rows AND every `__fpN` variant (which lines differ, against which golden). The variants were never compared: say which can pass and which record an older player.
2. Fix each cause as a rule, not as a special case for this test. The two width lines are font metrics: find which font the field uses and where 63 and 10 come from before you touch a metric, and price every other text row that the change moves.
3. A cause that needs a Flash answer the captures do not give: write the request with a built SWF, and finish the others.

Expected: the rows flip only when ALL their causes are fixed, so finish the cheap five even if a metric line resists, and say exactly what is left. Gate: every gnash `TextField*`, `TextFormat*`, `Selection*` row, the AVM1 `edittext_*` and
`textfield_*` rows, and the text fixtures of `regression/`, in both modes where `action.c` is touched. Out of scope: device-font metrics in AVM2 (sibling `w1-device-text`).
