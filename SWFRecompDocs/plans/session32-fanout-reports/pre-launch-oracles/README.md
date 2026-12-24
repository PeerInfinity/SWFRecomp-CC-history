# FP32 captures taken before wave 1 (Linux projector 32,0,0,465, 2026-12-24)

Each directory holds the source, the SWF and a `test.toml`; `<name>.<quality>.lnx.png` / `<name>.lnx.txt` next to it is Flash's answer. "Ours" was not compared unless stated.

## Pictures

| capture | what it asks | where the layout is |
|---|---|---|
| `low_turnback` | LOW: 216 quadratics that turn back in y (request 1 of `w3-low-curves`) | header of `Test.as` |
| `low_caps` | LOW: one round-capped 28 px leg every 7.5 degrees, widths 6, 8, 10, 12 (request 2) | header |
| `low_flat` | LOW: 800 curves that start or end flat, h = 3 to 12 (request 3) | header |
| `low_thin_curves` | LOW: curved strokes 1, 2 and 3 px wide (new lead 1 of the same report) | header |
| `low_avm2_text` | LOW: DefineFont3 text in AVM2 fields: flat, at a fraction of a pixel, scaled, rotated 20 degrees (request 3 of `w3-low-residues`) | header |
| `avm2_turned_bitmap` | HIGH and LOW: AVM2 `Bitmap` at 10, 30, 45, 90, 200 degrees, scales 1, .4, 1.15, smoothed or not | header |
| `avm1_loaded_image` | HIGH and LOW: a PNG loaded with `loadMovie` at 20 to 150 %, whole and fractional positions, rotated; `attachBitmap` 1:1 at .1 to .9 px | header of `avm1_loaded_image_high/Test.as` |
| `avm2_turned_text` | HIGH: text fields on turned (3D) objects, with sizes and bounds in the trace | header |
| `define_shape_style_count_swf{1,2}` | HIGH: the upstream goldens `output.fp32` are FP32 pixel for pixel (0 channels off). We fail both by 2,800 channels | the test itself |

Read off the captures already:

- **`attachBitmap` 1:1 at a fraction of a pixel is never antialiased or resampled, at either quality.** The texture is copied unchanged to a whole pixel, for smoothing on and off.
  HIGH: offsets .1 to .3 stay, .4 to .9 move by one. LOW: .1 to .5 stay, .6 to .9 move by one. That is the known snap (1/4 px at HIGH, whole px and ties to even at LOW), then
  the pixel-centre rule: at HIGH .4 snaps to .5, where the first pixel's centre lies exactly on the edge and is left out.
- **`direct_shot.py` ignored `test.toml`'s quality until today** (fixed in the main repo): a LOW picture taken with it before 2026-12-24 is HIGH.

`win-vs-lnx/` compares FP32 on Windows and Linux at LOW for 18 image rows (`RESULTS.txt`; `run.sh`, `compare.py`):

- The ten `visual/blend_modes/*` goldens and `avm2/symbol_class_conflict` are FP32 exactly: real gaps.
- `doubleAndRegister` (0 channels between the platforms), `MaskTest` (2), `acid-gradient-2` (8), `displayobject_opaque_background` (8), `masks` (21) and `acid-blend` (25, one level) have goldens that are not Flash: `flash_fixes` candidates.
- `acid-color-0`, `acid-gradient-0` and `from_shumway/gradient` differ between the platforms: no swap.

## Traces

| capture | Flash | what it settles |
|---|---|---|
| `avm1_pen_rounding` | AVM1 pen coordinates are **truncated toward zero** to a twip: 9.34 gives 9.3, -9.33 gives -9.3, 0.0375 gives 0 | `drawingQuantizeTwips` is right; the AVM2 rule (nearest twip) must NOT be copied to AVM1. The other lines (curve control points, line width in the bounds) are to be compared |
| `avm1_hittest_strokes` | `hitTest(x, y, true)` moves the point to a whole pixel, a half to the even one, for thin and thick strokes, outlines and timeline shapes too, not only for fills of the drawing API (`regression/avm1_hittest_drawing_edge_rule`). A 0-width line at (.5, .6) is hit nowhere on the scanned line | compare all 298 lines with ours |
| `avm1_button_rewind/*` | a rewind over a surviving **unnamed** button uses one instance number for the button and one for each unnamed child clip of its UP state. Child in the over or hit state only: +1. Two children in every state: +3. A **named** button with one unnamed child: +1 (the child only) | the open row "buttons in a rewind" |
| `avm1_button_members/sv{6,7,8,9}` | below SWF 8 `blendMode`, `cacheAsBitmap`, `filters` and `scale9Grid` of a placed button read undefined and are ordinary members once written (own, any value, deletable). From SWF 8 they are accessors: no own property, a bad value is ignored, `delete` returns false. `tabIndex` is an accessor at every version; a bad value makes it -2147483648. `for..in` of a button lists `tabIndex,blendMode,cacheAsBitmap,filters,scale9Grid,getDepth,enabled,useHandCursor` | the open row of `w2-version-gating-land` |

gnash `Date-v5` to `-v8` (`ruffle_matched`, 6 lines each): FP32 prints `-6.77681005679424e+19` on three lines where the golden (Flash Player 10) prints `...748e+19` and we print
`-6.77680406097615e+19`; the fourth line asks whether `new Date()` is after April 2007, and our clock is mocked to 2001.

## Not run

Everything that needs the mouse (`Sprite.hitArea`, `sprite_dropTarget`, the button rows of gnash misc-ming): the oracle has no mouse input.
