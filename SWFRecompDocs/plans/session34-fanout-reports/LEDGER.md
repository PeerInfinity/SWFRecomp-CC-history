# Session 34: ledger of expected changes

Baseline: graphics run `51879825415`, no-graphics `51879827536`, code `ecd4d7731`: trace 5,421 pass / 81 ruffle_matched / 75 failing of 5,577; pixels 870 pass / 41 fail / 9 ignored.

| # | Landing | Trace | Pixels | Checked here before the commit |
|---|---|---|---|---|
| 0 | `0a73f053a`: five root pictures | no change | five rows measured against new pictures, all pass | the five rows |
| 1 | `w1-curve-steps` | +5 new rows, all pass | +5 new rows, pass and exact; 13 rows and four root rows closer; no verdict changes | 19 rows with pictures: every number as in the report; browser link |
| 2 | `w1-mouse-rest` | +4 new rows, all pass, both modes | no change (`avm1/mouse_events_visible_enabled` keeps its 3,610) | 12 mouse rows in graphics, 10 in no-graphics; the four goldens equal the captures; browser link |

Limits lowered by #1 (look for a sibling's change first if one goes red by a few channels): table in `w1-curve-steps-report.md`.

For closeout: register §1b (curve steps up to version 12) is closed by #1; the playbook can say how the fixed point works (points 16.16, steps 8.24, each cut down).
