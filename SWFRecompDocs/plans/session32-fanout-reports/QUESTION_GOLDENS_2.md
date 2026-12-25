# Second question for the maintainer: expected outputs that need a ruling

Prepared and sent by `s32-coordinator-4`, 2026-12-24. A golden is replaced without asking only when Flash Player 32 gives the same result on Linux and on Windows. These cases do not meet that rule. Each letter can be answered on its own.

| | Test | What is known | Recommendation |
|---|---|---|---|
| a | `visual/simple_shapes/scroll_rect_mask`, `visual/avm2_button_scroll_rect` | The goldens are Ruffle's pictures. Flash on Linux and on Windows differ from each other in 4 and 6 channels, and from the goldens in 11,612 and 54. The worker's measurement: ours equals the Linux picture exactly, so both would pass | Use the Linux recording |
| b | `from_shumway/acid/acid-text-escape` | The golden is 13,844 channels off Flash; Linux and Windows differ in 6 channels by one level. The row would still fail | Use the Linux recording, so that the count measures the distance to Flash |
| c | `avm1/file_reference_list_browse_cancel` | The golden comes from Ruffle's test harness. Flash on Linux, with its file dialog cancelled, prints `fileList = ` and `target.fileList = ` with nothing after them, where the golden has `undefined`. Ours equals Flash. The dialog can only be operated on Linux. Without the change a passing row becomes a failing one | Use the Linux recording |
| d | `avm1/file_reference_list_browse_select` | The same first line. The rest needs a real choice of three files, which cannot be recorded | Change line 1 only, and keep the other lines |
| e | `avm2/sprite_dropTarget` | Flash on Linux logs a `TypeError: Error #1009` with one stack line, which the golden lacks. The recording is of the same SWF with one more script that prints `ready` first. The row would still fail | Add the two lines |
| f | `from_shumway/flash_text_TextField` | The golden is Flash's and stays. The test asks for the device font Arial, which cannot be shipped. Its three wrong lines are font measurements. Liberation Sans (SIL Open Font License) has the same measurements; the worker cut it to ASCII and renamed it. This changes the test's settings, not its golden. +1 trace row | Allow the font |

Captures: a in `session28-fanout-reports/lowq-recapture/png/`, b to e in `wave-1-captures/after-wave-3/` (`file_cancel_dialog`, `file_select`, `drop_target`), f in `w3-avm2-media/flash_fixes/`.
