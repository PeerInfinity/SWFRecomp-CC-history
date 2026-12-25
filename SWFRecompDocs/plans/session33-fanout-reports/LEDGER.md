# Session 33: landing ledger

Baseline: trace 5,397 rows = 5,237 pass / 86 ruffle_matched / 74 output_mismatch; pictures 795 = 711 pass / 71 fail / 13 others. Code `d69e2afb5`.

| # | slot | commit | trace flips expected | picture flips expected | numbers that move |
|---|---|---|---|---|---|
| 1 | w1-pixel-tail | `fdecd7f87` (merged by accident, see below) | new `regression/cached_button_low` | the same row, new, pass | `avm2_turned_vary_low` by 1 px |
| 2 | w1-high-loaded-fills | `60b0a690e` | new, pass: `regression/avm{1,2}_child_shapes_{high,low}` | the same four, new, pass (goldens Flash LNX, budgets 3574, 342, 3288, 165) | `avm2_parent_child_render` 914 to 744 (limit 1000 to 800), `avm1_imports_avm1` |

**The accident:** the watcher's `git fetch` and a `git pull` ran at once and shared FETCH_HEAD, so the pull merged the slot branch. The code is that slot's final patch; the reports were deleted from main again. The watcher now fetches with `--no-write-fetch-head`, and the coordinator uses `git fetch origin master && git merge origin/master`, never a bare `git pull`.

**Changed while landing #2:** the fixtures crashed the real Flash Player (a morph with only FillStyle1; FileAttributes not first). The generator was corrected and the SWFs regenerated. Flash's two halves: 0 channels apart at HIGH, 12 and 9 at LOW.

## Interim gradings
