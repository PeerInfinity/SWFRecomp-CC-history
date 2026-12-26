# Flash captures before wave 1 (Flash Player 32, Linux, `direct_shot.py`)

Status 2026-12-25: `text_ties/` (22 movies, HIGH) and `duplicate_font/` (5 movies, HIGH and LOW) are taken.
The `duplicate_font` movies hold a commercial font and are not committed: `duplicate_font/make_probes.py <repo root> <output dir>` makes them again.

- `mouse/`: `flash.1.txt`, `flash.2.txt` = two runs of `run_trace.py --mouse --type-after ready` (`coord-scripts/mouse.sh`), uncut.
- `circles/`: `direct_shot.py`, HIGH.
- `root_goldens/`: the regression rows of `ruffle-tests/wrapper_goldens.txt`. `.pinned.png` = `direct_shot.py`; `.root.png` = `coord-scripts/nopin.py`, the movie as the projector's first root; for LOW rows a copy whose first action sets `_quality` (`set_low.py`).

## What the pictures show (whole-picture comparisons only; no rule fitted yet)

- **Version of the movie that holds the text:** version 12, version 13 and AVM2 give the same picture, byte for byte, for all three pairs; versions 8 and 9 differ.
  Session 33 wrote "12 or less has the half pixel": that is wrong. AVM1 at 10, 11, 12, 13 equals AVM2; 9 differs from that by 26,451 (gf) and 27,090 (RS) channels, 8 by 180,459 and 194,970; 8 and 9 differ by 180,540 and 195,600.
- **`duplicate_font`:** with both fonts renamed alike ("Imqact") 6,096 channels change, so the name "Impact" itself matters, not only that two fonts share a name.
  With one font renamed 6,900 or 4,110 change, with two different new names 6,933. HIGH and LOW are equal.
- **Fonts with the same outlines:** the zones of the font that is USED first count for both, whatever the order of definition (`same_5`: defined nz, ne; ne used first; both blocks look like ne).
  The second font's block is not quite the first one's: 168 to 336 channels differ. Not explained.
- **Root pictures:** with the movie as the root our build is exact in `cached_disc_low` and `lowq_pen_ties`, as the rule "edges by the version of the root" predicts. Rows full of curves are farther off than against the wrapper's picture
  (`avm1_stroke_turned_curves` 420 channels, 9 before; `avm1_thick_stroke` 250; `scene_edges_high` 500 of more than 2 levels): below version 13 the steps of curves differ, straight edges do not.
  `lowq_sample_point_probe` shows no bitmap fills when it is the root (pinned or not), so its golden stays the wrapper's.
- **Circles:** versions 8 and 13 differ in 648 px of `circles_*` and 1,281 px of `one_*`.
- **Mouse:** in each of the three movies all eight traces (SWF 6, 7, 8, 10, two runs each) are equal, so the rules do not depend on the version and nothing in them is a race. One version of each is enough for a fixture. Our build differs from all three on master `0a73f053a`.
