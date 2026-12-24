# Session 32, interim 1: what is expected to move

Baseline: graphics `51635935908` (`40a32b3cb`), pixels `51580925053`. Written before the run; one line per landing.

| slot | state | trace | images | notes |
|---|---|---|---|---|
| seven LOW goldens (`62e00abbc`) | landed | none | 0 moves, all seven stay failing | counts change: graded against Flash now |
| w1-device-text | HELD for its four Flash captures | +3 (`device_font_no_ink`, `edittext_device_transform_metrics`, `_negative`) | +1 (`avm2/bitmapdata_draw`) | `visual/fonts/device-font` already fails, 711 to 3720 against Ruffle's own picture. Rounding is up on Linux; which way Windows rounds is open. Needs `categories=full` |
| w1-global-builders | HELD: the worker's regression check was still running when its report arrived | +1 pass (`global_proto_decls`), `global_proto_decls_delete` mismatch to `ruffle_matched` | none | gnash `argstest-v6/v7/v8` still fail, with far fewer lines. Ordinary movies start 2% slower in instructions (6.147 M to 6.270 M). `trace` called through a variable now prints nothing: check rows for lost lines. No graphics run yet |

## Flash captures waiting for the machine (quiet window until about 13:00 on 2026-12-24)

1. w1-device-text 1: `device_metrics`, Linux and Windows (compile `Test.as` first; install the two fonts of its `test.toml`).
2. w1-device-text 2: gnash `TextFieldTest`, Linux, with the test's `fonts.conf`.
3. w1-device-text 3: `visual/fonts/device-font`, Linux, LOW, direct, both Tinos files.
4. w1-device-text 4: `edittext_device_transform_negative`, Windows, `TestFont.ttf` installed.
5. w1-global-builders 1: seven fixtures in `w1-global-builders-fixtures/` (generate with `mk_differential.py` and `mk_identity.py`), Linux; compare with each `ours.txt`.
6. w1-global-builders 2: `avm1/global_proto_decls_delete`, Linux, without `--log-warnings`: possible replacement golden.

## Leads for wave 2

- `TextFormat-v7/-v8`: embedded imported font, name lookup misses in `textFormatGetTextExtent` (cause and numbers in the w1-device-text report). Fix the `NO_GO_REGISTER.md` line that calls it device-font metrics.
- Right-aligned EMBEDDED text stops one twip short (`edittext_device_transform_layout`, 8 lines): price all right-aligned embedded rows.
- `flash_text_TextField2`: our embedded `Times Roman` field wraps after two letters.
- `global_instance_decls`: eleven one-constructor rules, about 40 lines of code, would make it a pass (w1-global-builders report, section 4).
- In a child movie of the other version group: a text field is not an instance of the child's `TextField`, and `NetStream.time` is undefined.
- The first `new Color` overwrites a script's own `Color.prototype.getRGB`.
