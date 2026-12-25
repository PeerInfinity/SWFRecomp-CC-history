# Question for the maintainer: expected outputs that need a ruling

Prepared by `s32-coordinator-3`, sent by `s32-coordinator-4`. **Answered ⚖ the maintainer 2026-12-24:** a to e and g as recommended, landed as `7201a51d1`. For b a new recording was asked for first; two new Windows runs give the two lines as expected. f: `DefineTextTest` stays as it is, because it is Ruffle's test.

A golden is replaced without asking only when Flash Player 32 gives the same result on Linux and on Windows. These cases do not meet that rule. Each letter can be answered on its own.

| | Test | What is known | Recommendation |
|---|---|---|---|
| a | Six gradient pictures, listed under "Golden swaps" in `w2-gradients-report.md` | The Linux and Windows recordings do not agree completely | Use the Linux recording |
| b | `GradientFillTest`, `output.fp10.txt`, lines 225 and 230 | A Flash 10 recording. Flash 32 on Windows gives other values. +1 trace row | Use the Flash 32 values |
| c | `avm1/global_proto_decls_delete` | The golden is a Windows recording. Ours equals Flash 32 on Linux | Use the Linux recording |
| d | `avm1/get_variable_in_scope` | The golden is an older recording. Flash 32 prints two warning lines that it lacks, the same on Linux and Windows. +1 trace row expected. Same kind of case as `getvariable-v6` to `-v8`, which were ruled on | Use the Flash 32 recording, keep the old one beside it |
| e | gnash `loadMovieTest` and `ButtonEventsTest` | Flash 32 on Linux equals the goldens except for trailing blanks (9 and 3 lines). The mouse replay does not run on Windows, so there is no second platform | Accept the Linux recording alone |
| f | `DefineTextTest` | Needs one more `Wait` in its `input.json`: a change to the test's input, not to its golden | Allow it |
| g | `visual/filters`: `bevel*`, `glow`, `glow_with_alpha_strength`, `glow_without_composite_source`, `drop_shadow`, `drop_shadow_angles`, `displacement_map`, `blur_size_grows`; and `avm2/bitmapdata_applyfilter_blur` | The goldens are Ruffle's pictures. Linux and Windows Flash differ, mostly in the host's label font. Ours is much closer to Flash than to the goldens, but not equal, so these rows would still fail | Use the Linux recordings, so that the remaining count measures the distance to Flash |

The captures for d and e are in `wave-1-captures/after-interim-3/`, those for g in `wave-1-captures/wave-2-prep/filters-gradients/`.
