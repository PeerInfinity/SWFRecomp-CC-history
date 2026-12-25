# Flash captures of wave 7 (2026-12-25, Flash Player 32, Linux)

- `w7-field-variables/<movie>/`: `flash.txt` = `run_trace.py` (direct, uncut); `flash.nopin.png` = `coord-scripts/nopin.py`, HIGH, 5 s after the start.
- `w7-align-zones/`: all nine with `direct_shot.py` at HIGH. The `avm2_*` movies use `stage` in their constructor, so `run_image.py` cannot load them; at SWF 13 and later the root's version draws the same edges. Every movie shows glyphs.
- `w7-event-order/`: `run_trace.py`, direct, uncut; `.1` and `.2` are two runs (equal). The mouse movies with `--mouse --type-after ready --max-duration 30`. `w7_hit_events` went on tracing until the time was up: use its beginning.
