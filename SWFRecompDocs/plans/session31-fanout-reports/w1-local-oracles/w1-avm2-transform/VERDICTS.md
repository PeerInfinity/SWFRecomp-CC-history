# w1-avm2-transform answers (coordinator, 2026-12-23)
- `rotation_nan_probe`: the rule landed as `cache_scale_rotation` in `avm2_display.c`.
- `thick_stroke_hit_probe`: thick closed outlines are not hit in the centre hole from some width up (about 60 for the circle, 120 for the square). No rule is fitted yet. It is what is left of
  `avm2/graphics_draw_graphics_data` (last 6 lines).
