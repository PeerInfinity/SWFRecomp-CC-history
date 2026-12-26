# Flash captures before wave 1 (Flash Player 32, Linux, `direct_shot.py`)

Status 2026-12-25: `text_ties/` (22 movies, HIGH) and `duplicate_font/` (5 movies, HIGH and LOW) are taken.
The `duplicate_font` movies hold a commercial font and are not committed: `duplicate_font/make_probes.py <repo root> <output dir>` makes them again.

Still to do: `mouse/` (two overlapping buttons that both have methods; `enabled = false` on a clip with clip events or `trackAsMenu`; SWF 6, 7, 8, 10),
`root_goldens/` (the 11 regression rows of `ruffle-tests/wrapper_goldens.txt`, pinned and with `coord-scripts/nopin.py` of session 33).

## What the pictures show (whole-picture comparisons only; no rule fitted yet)

- **Version of the movie that holds the text:** version 12, version 13 and AVM2 give the same picture, byte for byte, for all three pairs; version 8 differs.
  Session 33 wrote "12 or less has the half pixel": that is wrong for 12. The change lies between 8 and 12. To do: `ties_Tl` at versions 9, 10, 11.
- **`duplicate_font`:** with both fonts renamed alike ("Imqact") 6,096 channels change, so the name "Impact" itself matters, not only that two fonts share a name.
  With one font renamed 6,900 or 4,110 change, with two different new names 6,933. HIGH and LOW are equal.
- **Fonts with the same outlines:** the zones of the font that is USED first count for both, whatever the order of definition (`same_5`: defined nz, ne; ne used first; both blocks look like ne).
  The second font's block is not quite the first one's: 168 to 336 channels differ. Not explained.
