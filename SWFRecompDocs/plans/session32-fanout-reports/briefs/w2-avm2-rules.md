**Small AVM2 rules against new Flash captures (IMPLEMENTATION).**

Read `w1-avm2-small-report.md` first; its patch is on master. Its five oracle requests have been run: `wave-1-captures/w1-avm2-small/` (the README there has one line per file). Build the SWFs with `w1-avm2-small-oracles/build_oracles.py`; the `.as` files need mxmlc, which you do not have, so ask for a built SWF only if you cannot test a rule another way: hand-assemble
the ABC, or write the check into an existing fixture. Compare by reading the source against the capture.

1. `ConcatIdentity`: FP32 prints `true` for `one block`, `nested`, `in try` and `across a call`, and `false` for `locals`, `across a label`, `two calls`, `other method` and `loop`. Our rule excludes methods with exception handlers: `in try` refutes that.
2. `TypedNulls` and `BlendAlpha` (11 modes over 10 x 10 alphas): derive what each capture says, fix ours, and hold two blend modes out of the fit.
3. `WeakKeys` (three identical runs): when does each weak key go? Our collection every 512 KB below 8 MB was chosen, not measured. Also measure what it costs in a movie with a weak dictionary.
4. `text_l*_r*`: half up or half to even for a centred `autoSize` field.
5. `AtomSort` on both platforms: check the 2^28 and 2^53 limits, and integers above 2^31.
6. `simplebutton_childevents_script_order`: `button_{a,b,c,d}`. Record order and depth do not matter, exchanging the characters does; `a` does not repeat the golden's order. Test the idea that the order is that of a hash table; if it is, write the NO-GO with that reason.
7. `avm2/displayobjectcontainer_stopallmovieclips_nonconstructed` (15 lines, `ruffle_matched`): check the provenance of the golden, then fix it or price it.
8. A `flash.utils.Timer` listener probably shows `dispatchEventFunction`, `dispatchEvent` and `Timer/tick` frames in a stack trace: unverified, so write the oracle request (with a hand-assembled SWF) and change nothing.

`categories=full`; run GC stress on every dictionary row.
