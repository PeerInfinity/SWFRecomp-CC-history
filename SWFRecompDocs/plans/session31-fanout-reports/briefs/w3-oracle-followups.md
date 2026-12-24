**Rules a Flash Player 32 capture corrected after wave 2 landed (IMPLEMENTATION, eight small items).**

Read `w2-local-oracles/VERDICTS.md` first: every row marked "fix" is yours, and the traces and probe sources beside it are the evidence. A capture overrules the wave-2 report where they differ. The
wave-2 reports (`w2-avm1-text-report.md`, `w2-avm2-text-report.md`, `w2-init-action-order-report.md`) say where each rule lives in the code.

1. TextSnapshot: `color` with alpha, `indexInRun`, the corner rounding, and the hit test left of the text (`action.c`, `textSnapshotCapture` and below). `TextSnapshotTest` must stay `pass`.
2. SWF 5 strings: raw bytes from `XML.load` / `loadVariables`, `fromCharCode` above 255, and case changes byte by byte. `String-v5`, `XML-v5`, `avm1/swf5_encoding` and `avm1/form_loader_encoding_2` must stay `pass`;
   where one of their Flash goldens contradicts the capture, say which condition separates them.
   Flash's `trace` writes raw bytes. The expected files are UTF-8, so keep our spelling of a lone byte and say so in the code comment.
3. AVM2 `replaceSelectedText` / `replaceText` / `appendText`: below SWF 11 an unfocused field is not replaced but inserted into, and its selection stays. This replaces the "off the stage, start 0" guess.
   `edittext_set_text_same_after_edits` must stay `pass`.
4. `defaultTextFormat` after an edit takes the paragraph properties too. `edittext_set_html_same` shows alignment staying behind: find what separates the two (the capture used `appendText("")` after `setTextFormat`).
5. `recreateTextLine`: compare every property on the `recreate` line.
6. Inherited `onConstruct` on clips the timeline places, in any frame (`actionDispatchPlacedOnConstruct`, `queue_placed_onconstruct`). It must cost nothing in a movie that never defines the handler: no allocation per placement.
   Several gnash rows define `MovieClip.prototype.onConstruct`; sweep them all.
7. Instance numbers in a rewind for text fields and buttons, counting a button's unnamed children (`ng_rewind_take_instance_number`). Only one button shape was captured: say which part is assumed.
8. Turn the captured SWFs into `regression/` fixtures where the trace is deterministic. Rebuild them from the archived generators; the capture is the golden.
   Add an `[image_comparisons]` block to `avm1_embed_mixed_style_v8` from `mixed_style_v8.lnx.png`.

A row marked "fix" that would lose a Flash-golden pass is not to be forced: report the conflict. Grade with `categories=full`. Gate: every row that uses the touched calls (scan the SWFs), the whole `regression` suite, and the render canary.

Code baseline: SWFRecomp-CC master `d9e2d5856` or later; it holds all three wave-2 patches these rules come from.
