**gnash and AVM1 rows with a Flash golden and no owner: `Date`, `XML-v8`, `loadMovieTest`, `Stage`, `NetStream-SquareTest` (IMPLEMENTATION).**

1. `actionscript.all/Date-v5` to `-v8` (6 lines each). Two causes. (a) `Date.as:345`, `:347`, `:349` print a time made from NaN and the infinities. FP32 (Linux and Windows) prints `-6.77681005679424e+19`, the golden is Flash Player 10
   (`...748e+19`), we print `-6.77680406097615e+19`. Find the cast that gives FP32's value (and check `avm1/date`, whose accepted diffs name the same casts: `ruffle-tests/policy/ACCEPTED_DIFFS.md`). (b) `Date.as:230` asks whether `new Date()` is after April 2007 and
   our clock is mocked to 2001: `verify_output.py` reads `mock_date_time` from `test.toml`, so propose the value. The coordinator adds the golden and `test.toml` corrections to `flash_fixes`: hand over the exact files. Expected: 4 rows.
2. `actionscript.all/XML-v8` (21 lines, golden = FP32): Flash's recording has no block from the `onLoad` of `gnash.xml`. Find out why Flash never gets there (load refused, or the recording cut) before you change anything.
3. `misc-ming.all/loading/loadMovieTest` (9 lines).
4. `actionscript.all/Stage-v6` to `-v8` (14 lines each): the lines come from the recording's window being resized. Say which lines a deterministic player can print; if the golden records a fixed sequence of resizes that a test setting could describe, price it.
5. `misc-ming.all/NetStream-SquareTest` (79 lines): sort the lines by cause; fix what is a rule.

Diff every row first, small causes first. Out of scope: rows whose golden is Windows-only (`w1-platform-rows` prices them), TextField rows, rows that send input.
Gate: the whole of `from_gnash/actionscript.all` that uses Date, XML or loading (argue the list), `avm1/date*`, `avm1/xml*`, `avm1/loadmovie*`, both modes.
