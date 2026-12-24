# Session 32, interim 1: what is expected to move

Baseline: graphics `51635935908` (`40a32b3cb`), pixels `51580925053`. Written before the run; one line per landing.

| slot | state | trace | images | notes |
|---|---|---|---|---|
| seven LOW goldens (`62e00abbc`) | landed | none | 0 moves, all seven stay failing | counts change: graded against Flash now |
| w1-device-text | HELD for its four Flash captures | +3 (`device_font_no_ink`, `edittext_device_transform_metrics`, `_negative`) | +1 (`avm2/bitmapdata_draw`) | `visual/fonts/device-font` already fails, 711 to 3720 against Ruffle's own picture. Rounding is up on Linux; which way Windows rounds is open. Needs `categories=full` |

## Flash captures waiting for the machine (quiet window until about 13:00 on 2026-12-24)

1. w1-device-text 1: `device_metrics`, Linux and Windows (compile `Test.as` first; install the two fonts of its `test.toml`).
2. w1-device-text 2: gnash `TextFieldTest`, Linux, with the test's `fonts.conf`.
3. w1-device-text 3: `visual/fonts/device-font`, Linux, LOW, direct, both Tinos files.
4. w1-device-text 4: `edittext_device_transform_negative`, Windows, `TestFont.ttf` installed.

## Leads for wave 2

- `TextFormat-v7/-v8`: embedded imported font, name lookup misses in `textFormatGetTextExtent` (cause and numbers in the w1-device-text report). Fix the `NO_GO_REGISTER.md` line that calls it device-font metrics.
- Right-aligned EMBEDDED text stops one twip short (`edittext_device_transform_layout`, 8 lines): price all right-aligned embedded rows.
- `flash_text_TextField2`: our embedded `Times Roman` field wraps after two letters.
