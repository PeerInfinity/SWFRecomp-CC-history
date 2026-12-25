**AVM2: `NetStream` events and seeking, weak keys, and the failing AVM2 trace rows (IMPLEMENTATION).**

1. **`NetStream`:** the AVM1 side got its seek rule from a capture (`w2-avm1-media-report.md`; `regression/avm1_netstream_seek`). The AVM2 side has its own implementation. `avm2/netstream_seek_flv` prints events the AVM1 capture does not have (`SeekStart.Notify`), and `NetStream.Seek.Complete` and `NetStream.Buffer.Full` are missing in ours. Find
   what the corpus goldens fix, build one AVM2 probe for the rest (seek during playback, seek while paused, seek past the end, `close()`, `play(null)`), and ask for the capture. `mxmlc` is not in the cloud: assemble the probe with `regression/_lib`, or send the `.as` for the coordinator to compile.
2. **Weak dictionary keys** (`wave-1-captures/README.md`, `weak_kinds`): a key in a reference cycle stays for all 300 frames in Flash, ours drops it; a `BitmapData` key stays until the first collection (frame 30, when allocations start), ours drops it at once. The other 13 kinds agree. Make both match if it costs no pass on a hot path: measure
   instructions with one allocation-heavy row and one dictionary-heavy row.
3. **The trace rows that still fail:** `avm2/bom`, `avm2/coerce_property`, `avm2/loader_load`, `avm2/soundchannel_position`, `avm2/sprite_dropTarget`, `from_shumway/esc`, `from_shumway/flash_text_TextField`, `from_avmplus/ecma3/Statements/eforin_001` and `_002`. Read their entries in `NO_GO_REGISTER.md` and `ACCEPTED_DIFFS.md`. For each: still
   true, or refuted by something that landed since? Fix what is now cheap, and rewrite entries that are out of date. A row that can only pass with a different golden is a question for the maintainer: give the evidence in two lines.
4. `flash_text_TextField` could pass with a shipped face that has Arial's metrics (Liberation Sans, OFL 1.1; see `w2-embedded-text-report.md`, leads, and `regression/avm1_textfield_layout_v8` for how a face is shipped). Try it and say what it does to the row; do not edit `fixes.json`.

Gate: `avm2` rows that name a changed class, all `Dictionary` rows, `categories=full`, both modes.
