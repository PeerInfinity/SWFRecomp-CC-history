**Rows whose test sends mouse or key input, all `ruffle_matched` (IMPLEMENTATION).**

| row | our lines | row | our lines |
|---|---|---|---|
| gnash `misc-ming.all/DefineTextTest` | 4 | `misc-ming.all/DragDropTest` | 4 |
| `misc-ming.all/key_event_test` | 5 | `misc-ming.all/ButtonEventsTest` | 13 |
| `misc-ming.all/ButtonPropertiesTest` | 19 | `misc-ming.all/KeyEventOrder` | 20 |
| `misc-ming.all/PrototypeEventListeners` | 23 | `avm1/edittext_onscroller` | 8 |
| `avm1/movieclip_library_state_values` | 2 | `avm2/sprite_dropTarget` | 15 |

Nobody has diffed most of these since s28, where they were marked untestable, because our Flash oracle has no mouse. That says nothing about the goldens: each `output.txt` is a recording of real Flash made with the same `input.json`.
Diff every row against its golden first and sort the lines by cause. Expect shared causes (event order between button, clip and listener; which object gets a key event; focus on click). Small rows first.

- An automated-input line can depend on the moment the input arrives: compare how `verify_output.py` feeds `input.json` with how Ruffle's runner does (`/root/ruffle/tests/input-format`, `tests/framework`), per tick. A harness timing difference is a harness fix.
- gnash rows print `PASSED` / `FAILED` lines and totals: a golden `FAILED` line means Flash itself fails gnash's check. Match it.
- `movieclip_library_state_values` reads `_xmouse`: find out where the recording's mouse was. If a line can only come from the recording host, say so and price the rest.

Rules, not special cases. Gate: every gnash misc-ming row, every AVM1 and AVM2 row whose directory has an `input.json`, the button and key fixtures of `regression/`, both modes.
