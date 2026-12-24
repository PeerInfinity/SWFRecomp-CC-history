**Rows whose golden is a recording of Flash Player 32 on WINDOWS (or on a host with a camera, a microphone or a sound card): what would it take, and what is really a gap? (DIAGNOSIS, measured prototypes welcome)**

`from_avmplus/as3/Types/Number/cos` (1 line), gnash `Math-v5..v8` (5 each), `ASnative-v5..v8` (39), `Microphone-v6..v8` (31), `Camera-v6..v8` (57), `MovieClipLoader-v7/v8` (118), `avm1/asnative_instrument` (172), `avm2/soundchannel_soundcomplete` (10),
`avm2/soundchannel_position` (74), `avm2/uncaught_errors_stringified` (15), `from_shumway/as3-loader/events/loader-events` (20), `from_shumway/flash_net_SharedObject` (1), `avm2/error_1034_debug_string` (19, a time zone in a Date string), `avm2/coerce_property` (1, an object address).

These have sat in the register as a soft NO-GO ("leave the dispositions") since s28. The harness has gained per-test settings since then (`mock_date_time`, `mock_platform`, shared objects, network policy: see `verify_output.py`), so the premise needs a fresh look: a golden recorded on Windows is still
Flash, and a test can be graded as "Flash on that host" when the host's part is a setting of the test and not a guess in the runtime.

For each row, diff it, then sort EVERY differing line into: (a) a real gap in our runtime that any Flash would show (fix or price it: s28 named the coverage of the `ASnative` table, `loadClip` of local media files with no events at all, `Microphone.get()`); (b) a property of the recording host
that a per-test setting could state (platform, time zone, device names, libm: does Windows' `cos` follow a known algorithm we could use for all platforms?); (c) not reproducible (timing, addresses).
Evidence: `session28-fanout-reports/trace-provenance.md` with its Linux and Windows captures in `trace-provenance/`, `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md` "Platform splits". Deliver a table with a price and the number of rows each step flips, a prototype of the class (a) fixes that are safe on their own
(they land as code), and a clear recommendation for class (b): the maintainer decides that one, so keep it apart and do not write settings into any `test.toml`.
