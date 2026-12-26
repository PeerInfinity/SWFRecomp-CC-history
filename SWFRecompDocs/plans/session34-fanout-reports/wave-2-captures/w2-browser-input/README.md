# Flash Player 32 for `w2-browser-input` (Linux projector, 2026-12-26)

`avm2_mouse_origin`: AVM2, frame rectangle from -30,20; the mouse of `input.json` (places from the window's top left corner) and one notch of the wheel down (X11 button 5). The movie is made by `tools/browser-test/input_probe/make_movies.py` (`avm2_wheel`, sha256 `66395463a101...`). With and without the window pin: the same trace.

- `down 120 200` for a press at 150,180: **Flash adds the start of the frame rectangle** to `stage.mouseX/Y`, and the button at -30,20 is hit.
- `wheel -3` for one notch down, and the field under the mouse goes from line 1 to 4: **3 lines a notch, up is positive** (Linux player; the delta on Windows follows the mouse settings).
