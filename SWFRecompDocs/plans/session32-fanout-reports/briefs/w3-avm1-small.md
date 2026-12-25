**Small AVM1 rules with a capture, and the rest of the failing AVM1 trace rows (IMPLEMENTATION).**

1. **`new XMLNode()` and `FileReferenceList.fileList`.** Flash's answers are in `wave-1-captures/after-interim-3/gi_probe_v{6,7,8,9,10,15}.lnx.txt`, made by the SWFs in `w2-global-instances-oracle/`. Ours differs in six lines from SWF 8 up and four in 6 and 7: `new XMLNode()` with 0 and 1 arguments has no `toString` and no `nodeType`
   (ours builds an element `< />`), and a new `FileReferenceList` has an EMPTY `fileList` (ours has one undefined element). Make all six probes match and add three of them as `regression/` rows.
2. **`avm1/globals_monkeypatch`** (mismatch): nobody has looked at it. Diagnose and fix, or say what it costs.
3. **`avm1/movieclip_library_state_values`** and gnash `KeyEventOrder`, `ButtonPropertiesTest`, `TextFieldTest` (all `ruffle_matched`): check `ACCEPTED_DIFFS.md` and `NO_GO_REGISTER.md` first. Where an entry names a rule that a later capture or patch changed, try again.
4. **Targets given as strings:** `setMask`, `startDrag` and `Selection.setFocus` still use `getMovieClipByTarget` and `getMovieClipByRelativeName` in `action.c`; `resolvePropertyTarget` (s32 w2-avm1-paths) is the right resolver. Measure with a probe, change, and ask for a capture.
5. **A function called as an object's method sees the caller's local variables.** `call` and `apply` are fixed (`CF_RESET_SCOPE`); do the same at the object-method call. This path is hot: measure `avm1/as2_oop` in instructions before and after.
6. `applyFilter` on an opaque bitmap can leave an alpha below 255 (`w2-avm1-media-report.md`, leads). An opaque bitmap always reads 0xFF.
7. `NetConnection.close()` does not close its streams and `play(null)` does not stop one; `Stage.fullScreenWidth` / `fullScreenHeight` read undefined; `System.Product.launch()`. Only where a capture exists; else write the request.

Gate: all AVM1 suites' rows that name a changed function, the `regression/` AVM1 rows, both modes for item 6 and 7.
