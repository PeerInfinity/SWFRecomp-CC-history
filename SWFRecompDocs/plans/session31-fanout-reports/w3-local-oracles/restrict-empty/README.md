# `TextField.restrict = ""` in AVM1 (FP32 Linux, SWF 6, 7, 8, 9, 10, 15, 2026-12-24)

- Through SWF 8: on a field without a restriction (`null`) an empty string leaves `null`; on a field whose `restrict` is a string it gives `""`.
- From SWF 9: always `""`.
- `null` and `undefined` give `null`; other values their string (`false` gives `"false"`). `new String("")` acts like `""`. `delete tf.restrict` does nothing. Dynamic and input fields are the same.

So `avm1/edittext_restrict` (`""` after `null`, SWF 7) and gnash `TextField-v6` to `-v8` (`""` after a string) are both right.
Not captured: what a user can type while `restrict` is `""`.
