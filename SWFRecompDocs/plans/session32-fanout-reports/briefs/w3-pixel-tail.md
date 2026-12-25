**Pictures at HIGH that miss by a little (IMPLEMENTATION).**

The failing pictures of interim 3 with few wrong channels (more than their tolerance allows), filters and LOW rows left out:

`avm2/bitmapdata_opaque` 4 · `visual/video/colorconversion/h263` 3 · `from_shumway/bitmapbuttons` 39 · `visual/fonts/duplicate_font` 39 · `acid-scale` 45 · `visual/avm2_button_scroll_rect` 54 · `visual/text/String_path_variable_button` 78 · `visual/simple_shapes/text_field_mask` 124 ·
`avm2/stage3d_bitmap` 177 · `acid-text-6` 186 and 21 · `avm2/loader_events` 188 · `visual/cache_as_bitmap/avm1_color` 230 · `visual/cache_as_bitmap/edittext_scroll` 287 and 289 · `visual/drawing_api/lines_in_open_fill` 385 · `avm2/blend_scroll` 391 · gnash `place_object_test` 444 ·
`visual/simple_shapes/scroll_rect_mask` 468 · `acid-text-escape` 480 · `visual/cache_as_bitmap/avm2_button` 520 · `acid-text-x` 594 · `from_shumway/gradientTransform` 718 · `Video-EmbedSquareTest` 732 · `flash_text_TextField` 966 · `avm2/graphics_draw_triangles` 978

1. **First ask whether each golden is Flash.** Known answers: `session31-fanout-reports/w3-local-oracles/pixel-provenance/`, `session28-fanout-reports/lowq-recapture/`, this session's `pre-launch-oracles/`. A table with one line for each row: golden Flash / Ruffle / unknown, quality of the golden, quality we grade at, our distance to Flash where a capture exists.
2. Group the rows whose golden is Flash by mechanism, and fix the groups, cheapest first. A row that needs less than an hour goes before a row that needs a day.
3. For a Ruffle golden with a Flash capture that we match: a `flash_fixes` candidate, with the counts. For an unknown one: the exact capture request.
4. A tolerance is never raised, and a Ruffle golden never chased.

Gate: every picture of the suites you touch, by md5 against clean master, each moved picture explained.
