# Flash Player 32 captures for wave 4 (2026-12-25, Linux projector)

| directory | what | how | found |
|---|---|---|---|
| `enlarged_bitmap/` | requests 1 to 4 of `w4-enlarged-bitmap` | `direct_shot.py`, `run_trace.py` (`*.lnx.txt`) | 15-bit bitmaps are drawn, opaque; AVM1 `loadBitmap` says `transparent` false for version 1, true for version 2 |
| `cached_low/` | requests 1 to 4 of `w4-cached-low` | same | `cacheAsBitmap` reads back `false` for undefined, '', 0 and null, `true` for 1 and 'false', and `true` as long as a filter is set |
| `scene_subpixels/` | requests 1 and 2 of `w4-scene-subpixels` | `direct_shot.py`; `scene_edges.png` with `run_image.py --screen` at HIGH | `edittext_placed_cxform`: AVM1 = AVM2, the far corner is 95 (10 of 16 sub-pixels), the other three solid; 27 channels off the exporter golden |
