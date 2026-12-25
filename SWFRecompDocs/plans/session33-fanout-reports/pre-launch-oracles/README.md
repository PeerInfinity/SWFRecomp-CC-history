# FP32 captures taken before the last three wave 1 slots (2026-12-25)

Each directory holds the source, the SWF, a `test.toml` and Flash Player 32's answer: `<quality>.<lnx|win>.png`, `<lnx|win>.txt`. The layout of the cells is in the header of each source. "Ours" was not compared.

| capture | what it asks | read off already |
|---|---|---|
| `turned_ties`, `turned_ties_avm1` | the entry of a linear ramp at every pixel, 42 gradient boxes, most of them turned; `BitmapData.draw` as text, the same shape on the stage in the picture (28 px below) | **AVM1 and AVM2 give the same number in every pixel of all 42 cells** (box and `Matrix` alike), so there is one rule. HIGH equals LOW. Stage and `draw` differ in 13 cells (9, 10, 11, 16, 20, 23, 27, 30, 32, 34, 35, 40, 41; 384 px in cell 27, 48 in 20 and 32, 1 to 21 in the others): the place on the target counts |
| `high_text` | embedded text at HIGH and LOW: sizes, fractional pens, turned, scaled, translucent, advanced | Linux and Windows are identical. Building it needs `LiberationSans-Regular.ttf` and `LiberationSerif-Regular.ttf` beside `Test.as` (free fonts, package `fonts-liberation`; not copied here). The outlines are in the SWF |
| `high_masks`, `high_masks_avm1` | edges of masks at HIGH: 16 kinds on white and on dark blue; AVM1 with `setMask` | a mask that is only a stroke hides everything (cell 14) |
| `turned_masks` | masks with a filter, `cacheAsBitmap` or alpha on turned and flat objects | a flat object that is not cached is cut by the plain outline whatever the mask has (row 2). A cached one follows the mask's alpha (row 3), and so do turned ones (rows 0 and 1). The cell of column 5 in row 0 is cut off on its right side |
| `scrollrect_root_low`, `scrollrect_root_high` | AVM1 clips on the root with a `scrollRect` (`direct_shot.py`) | all 32 are cropped at both qualities |

`regression/avm2_parent_child_render` at HIGH, the loaded movie, was captured in s32: `session32-fanout-reports/wave-1-captures/after-wave-4/`.

Linux against Windows: `high_text` and `high_masks` identical; `turned_masks` 34 channels by 1; `turned_ties`: only cell 14 (box 40 x 40 at 53.13 degrees), four pixels by 1 (rows 11, 14, 18, 21), all on ties, the same four in AVM1. So the angle's float arithmetic, not the walk, differs there: grade that cell against Linux, and do not fit on it.
