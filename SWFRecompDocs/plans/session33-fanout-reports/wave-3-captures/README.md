# Flash Player 32 captures for wave 3 (2026-12-25, Linux projector)

| directory | what | how | found |
|---|---|---|---|
| `blend_modes/` | requests 1 to 5 of `w3-blend-levels` | `direct_shot.py` (window), `run_trace.py` | `displayobject_blendmode`: the golden is 1 level off Flash at 11,200 channels; `overlay_onto_stage`: at 12,407 |
| `morph/` | requests 1 to 7 of `w3-morph-scan` | same; `cache_as_bitmap_morph` with `run_image.py --screen` at tick 4 | `cache_as_bitmap/morph`: equal to the capture of session 27, 2,832 channels one level off Ruffle's golden; Windows (`.win.png`) = Linux. `avm2_morph` traces `800080` where the golden says `7f007f` (`r5_in`, `r5_fill`) |
| `high_scan/` | `scan_text_mask.swf` of `w1-high-scan-cost` at HIGH | `direct_shot.py` | golden of `regression/text_curved_mask_high` |
| `scaled_window/` | requests 1 and 2 of `w3-scaled-window` | `direct_shot.py` (`--window 1280x480` for the last) | `box_edges`: AVM1 = AVM2, 0 channels apart, at LOW and at HIGH |
| `draw_text/` | both movies of `w3-draw-text` (AVM2 movie md5 `3865699d`) | `run_trace.py` | both end with `done`; not compared here |
| `xml/` | `xml_property_queries` and `default_ns_names` of `w3-xml-enumerable` | `run_trace.py` | the first: 13 of 441 lines differed from the first delivery, none from the second. The second: child and descendants of a QName, `attribute("@b")` and `xmlns=""` in the output differ |

`avm1_morph_shapes_*`: the movie as delivered crashes Flash Player, because one morph edge has FillStyle1 only (seen before in landing 2). It was captured after that edge was turned around so that it has FillStyle0; the corrected generator goes in with the landing.

`avm1_draw_blend_modes` was captured twice: with `null` for the matrix `BitmapData.draw` returns -4 and draws nothing, so the movie now passes `new Matrix()`; the trace kept here is the second one.
| `fill_paints/` | requests 1 to 5 of `w3-fill-paints` | `direct_shot.py`, `run_trace.py` | the four `translucent_bitmap` traces differ from ours in the JPEG with alpha (`src3`: Flash cuts `c * a / 255`); `avm2_child_bitmap_fill_*`: the two halves of `draw()` differ in Flash |
