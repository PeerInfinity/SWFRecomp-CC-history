# Session 34: ledger of expected changes

Baseline: graphics run `51879825415`, no-graphics `51879827536`, code `ecd4d7731`: trace 5,421 pass / 81 ruffle_matched / 75 failing of 5,577; pixels 870 pass / 41 fail / 9 ignored.

| # | Landing | Trace | Pixels | Checked here before the commit |
|---|---|---|---|---|
| 0 | `0a73f053a`: five root pictures | no change | five rows measured against new pictures, all pass | the five rows |
| 1 | `w1-curve-steps` | +5 new rows, all pass | +5 new rows, pass and exact; 13 rows and four root rows closer; no verdict changes | 19 rows with pictures: every number as in the report; browser link |
| 2 | `w1-mouse-rest` | +4 new rows, all pass, both modes | no change (`avm1/mouse_events_visible_enabled` keeps its 3,610) | 12 mouse rows in graphics, 10 in no-graphics; the four goldens equal the captures; browser link |
| 3 | `w1-font-ramp` | +7 new rows, pass | +7 new rows, pass; no verdict changes; `duplicate_font` 8,292 to 8,079 against its golden, `sprite_with_frames` 3,983 to 3 (before #5) | 14 rows: every number as in the report |
| 4 | `w1-avm1-names` | +16 new rows, pass | none | combined check of #3 to #6 |
| 5 | `w1-text-ties` | +6 new rows, pass | +6 new rows, pass; acid rows closer; `sprite_with_frames` further from its golden, which shows HIGH | the same |
| 6 | `w1-pixel-small` | +15 new rows, pass | +15 new rows, pass; `edittext_selection_color` and `bitmapbuttons` further away by 1 or 2 levels, inside their limits | the same |

Merge of #5 and #6 in `lqa_glyph`: the place of the text object is `flash_text_place` of #6 at both qualities; #6's 1/8 px for fields with zones at LOW is dropped, because its one witness (`sprite_with_frames`) has a golden drawn at HIGH.

Leads for wave 2: static text and fields ignore the colour transform they are placed with, and a DefineText with two colours is drawn in one (found by #3 and #6); ALPHA and ERASE children with an alpha of their own (#6); the sum after a filter follows Flash's repaint rectangles (#6); `acid-text-x`, large "pixel" text (#5); goldens of `acid-text`, `acid-chars`, `duplicate_font` that are not Flash's (`flash_fixes`); origin of the golden of `sprite_with_frames`: FP32 draws no green square, neither under the wrapper nor as the root.

Limits lowered by #1 (look for a sibling's change first if one goes red by a few channels): table in `w1-curve-steps-report.md`.

For closeout: register §1b (curve steps up to version 12) is closed by #1; the playbook can say how the fixed point works (points 16.16, steps 8.24, each cut down).
