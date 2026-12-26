# Flash captures of wave 1 (Flash Player 32, Linux)

- `w1-avm1-names/`: `run_trace.py`, direct, one run each, uncut; every trace ends with `end`.
  Second request (`avm1_names_more_*`): the same way.
- `w1-pixel-small/`: `shoot_all.sh` of the slot; `.direct.png` = the movie as the pinned root, `.wrapper.png` = `run_image.py`.
  **Three movies were wrong as sent:** `crop_high_a2_v13`, `crop_low_a2_v13` and `twips_a2_v13` stopped in Flash with ReferenceError #1056 (a named child on a sealed class). Their pictures are of the same movies with a dynamic document class: `make_probes_dyn.py` beside the pictures. Take that change over before you make fixtures.
- `w1-font-ramp/`: `direct_shot.py`, HIGH, one picture per movie (`<movie>.png`).
- `w1-mouse-rest/`: `w1_mouse_switch`, `coord-scripts/mouse.sh`, two runs, equal.
  Second round there: `advfield_*` at LOW, `sum_glow_*` at HIGH (these replace the first `sum_glow_*`).
- `goldens/`: `run_image.py`, LOW, tick 1, Linux and Windows. `acid-text`, `acid-chars`, `acid-textfield` and `duplicate_font` are the same on both; `acid-text-4` differs in 30 channels by 1, `acid-text-5` in 131,867.
  The golden of `acid-textfield` is this picture; those of `acid-text` (18,522 channels), `acid-chars` (3,024) and `duplicate_font` (8,070) are not. `sprite_with_frames`: neither picture has the golden's green square.
