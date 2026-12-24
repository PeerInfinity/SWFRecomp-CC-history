# `delete` on a text field's members (FP32 Linux, SWF 6, 7, 8, 10, 2026-12-24)

Every built-in member: `hasOwnProperty` false, `delete` false, value kept. Through SWF 7 `sharpness`, `thickness`, `antiAliasType` and `gridFitType` are ordinary members: own, and `delete` removes them.

## Lead for the next session: gnash `TextField-v6`, `-v7`, `-v8` (15 rows with their variants, all `ruffle_matched`)

With `restrict` fixed, these lines are all that differs from the golden (`output.fp13-17.txt`); the other variants were not compared:

| `TextField.as` line | versions | ours | golden |
|---|---|---|---|
| 811, 816 | 6, 7, 8 | `typeof(softref)` is `object` | `movieclip` |
| 848, 853 | 6, 7, 8 | bounds undefined | `xmin:10 ymin:10 xmax:100009 ymax:510` |
| 1115, 1117 | 6, 7 | `replaceSel` keeps a stale range: `Hject] string` | `HUHUU Text[object Object] string`, end index 20 |
| 1128, 1130 | 6, 7, 8 | `Neext`, end index 2 | `New text`, 5 |
| 1199 | 6, 7, 8 | `_root._parent = x` is dropped | `fake_parent` |
| the "width on autoSize=center" lines (2) | 6, 7, 8 | 60 | 63 |
| "After reducing _width: textWidth" | 8 | 9 | 10 |

SWF 6, 7 and 10 are the SWF 8 file with its version byte changed: `mtasc` writes a truncated file for this source below SWF 8.
