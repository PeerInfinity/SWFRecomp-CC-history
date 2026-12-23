**AVM1 single-owner rows with Flash goldens (IMPLEMENTATION, S to M each; do them in this order, stop when the time is better spent on the report).**

Read `w1-rm-avm1-gnash-report.md` (HOLD table), `w1-shared-objects-report.md` (leads), `w1-bitmap-filters-report.md`, and `w1-local-oracles/w2-prep/VERDICTS.md` (`avm1_misc`).
1. `avm1/jump_to_unknown_tag` (mismatch) and `avm1/jump_to_header` (`ruffle_matched`): new upstream tests, golden = FP32 exactly, no slot has looked at them. Read the upstream commit that added each
   (`git -C /root/ruffle log -- tests/tests/swfs/avm1/jump_to_unknown_tag`): a jump out of a DoAction body into other bytes of the file.
2. `avm1/sandbox_type_remote`, `avm2/sandbox_type_remote`: `verify_output.py` now serves localhost children over http. `System.security.sandboxType` must be per calling movie: `remote` for a movie loaded over http.
   Then remove the ignore entry whose reason no longer holds.
3. `from_gnash/misc-mtasc.all/levels`: `_level5.swapDepths(10)` turns `_level5` into `_level16394` (13 checks): re-key the level table, including name lookup and unload.
4. `from_gnash/actionscript.all/Transform-v8`: (a) 8.8 color multipliers do not clamp to -128; (b) `_xscale`, `_yscale`, `_rotation` keep the old value after `transform.matrix = m`. w1-avm2-transform changed the
   AVM1 rotation and scale storage since that was written: re-measure first.
5. `from_gnash/actionscript.all/BitmapData-v8` (six `near()` lines, edge pixels of `draw()`), `from_gnash/misc-ming.all/loading/LoadBitmapTest` (JPEG `transparent` is false; `func('img1')` with a level as `this`),
   `from_gnash/misc-ming.all/masks_test` (16 lines, mask hitTest), `from_gnash/misc-ming.all/DrawingApiTest` (1 line, a curve-edge hitTest).
6. From the FP32 capture `avm1_misc`: `applyFilter` with a DisplacementMapFilter whose map is undefined or disposed copies the source and returns 0; `ColorMatrixFilter` on transparent pixels. Turn the capture into a
   `regression/` fixture; every line of it must match.
7. `regression/avm1_hittest_hairline` is the one failing row of our own suite. Read its README line, say whether its golden is FP32, and fix it if a small rule does.
Dispositioned, do not touch: `pixelDissolve`, `set_property_values/swf4`, `globals_monkeypatch`, `external_interface_monkeypatch`, `GradientFillTest`, ASnative, Inheritance.
