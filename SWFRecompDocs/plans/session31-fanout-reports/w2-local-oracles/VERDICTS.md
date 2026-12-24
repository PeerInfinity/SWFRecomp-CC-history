# Flash Player 32 answers to the wave-2 oracle requests (2026-12-23)

Linux projector, direct and window-pinned unless a file name says otherwise. "Ours" = the worker's recorded output, or a reading of the code.

## w2-avm1-text
| question | Flash | ours | action |
|---|---|---|---|
| `getTextRunInfo` `color` | 0xAARRGGBB: opaque prints 4279312947, alpha 0x80 prints 2148606515 | 1122867 (no alpha) | fix |
| `indexInRun` | counts from the start of its own static text (0 for snapshot indexes 4 and 8) | snapshot index | fix |
| `corner2x` / `corner2y` | 25.65; 41.25 and 88.75 for the text scaled by 2 | 25.6; 41.2 and 88.8 | fix the rounding |
| `hitTestTextNearPos(5, 25, 5)`, left of the text | -1 | 0 | fix |
| SWF 5 `trace` | writes the raw bytes, valid UTF-8 or not (`swf5_bytes.lnx.raw.txt` is not a UTF-8 file) | cp1252 decoding when invalid | see the brief |
| SWF 5 `XML.load`, `loadVariables` | keep the file's bytes: `ö€` stays 5 characters, a BOM is 3 characters | second cp1252 conversion | fix |
| SWF 5 `String.fromCharCode(256)`, `(865)` | the high byte, then the low byte unless it is 0: `ord` 1 and 3 | one 16-bit character | fix |
| SWF 5 `toUpperCase` / `toLowerCase` | byte by byte over cp1252/Latin-1: E9 to C9, C9 to E9, C3 A9 lowers to E3 A9 | ASCII only | fix; check against the ASnative golden lines |
| runs in a missing style at SWF 8 | draw nothing, later runs move left (`mixed_style_v8.lnx.png`) | same by trace | add an `[image_comparisons]` block |

## w2-avm2-text
| question | Flash | ours | action |
|---|---|---|---|
| when `replaceSelectedText` replaces a selection | SWF 11 and up: always. SWF 9 and 10: only when the field has the focus; otherwise the text is inserted at the selection's start and nothing is removed. On or off the stage makes no difference, nor does the start index (`sel_caret/`, header versions 9 to 14) | exception only off the stage, start 0 | fix |
| caret after an edit on an unfocused field below SWF 11 | `replaceText(1,3,"Z")` leaves the selection where it was (2,2 after the earlier insert) | caret after the text | fix |
| `defaultTextFormat` after an edit | takes every listed property, alignment, margins, indents, leading, bullet, letter spacing and tab stops included (`paragraph` line) | alignment and the paragraph properties stay behind | re-check against `edittext_set_html_same` |
| advances per anti-alias and grid-fit mode | no difference in any mode at sizes 13, 37, 100 | same | the pixel-grid-fit reading of `acid-text-x` is refuted; its field stays open |
| `recreateTextLine` | resets filters, scrollRect, colour transform, cacheAsBitmap, mouseEnabled, mouseChildren and doubleClickEnabled to their defaults, and userData to null | see report | compare and fix |
| `bottomScrollV` in a field lower than a line | equals `scrollV` | same | proven |

The probe's `advances` font holds only `a` and `b`: `getCharBoundaries` is null for the other two letters.

## w2-init-action-order
| question | Flash | ours | action |
|---|---|---|---|
| first `__proto__` read in an init action | the quirk exists at SWF 7 only, not at 6 or 8, whether or not `MovieClip` was named (Linux pinned and unpinned, Windows at 7 and 8) | SWF 7 and up, unless named | fixed at landing |
| inherited `onConstruct` on a placed clip | runs for every placed clip, in any frame, before the frame's script; `this` is the clip | not run | fix |
| instance numbers a rewind takes from a surviving unnamed object | sprite +1, text field +1, button +2 (its unnamed child clip takes one too) | sprite only | fix |

## w2-high-sample-bias
| question | Flash | ours | action |
|---|---|---|---|
| `avm1_lines_in_open_fill`, HIGH, frame 1 | pixel-identical to the AVM2 twin's image | golden borrowed from the twin | confirmed |
| does a bitmap fill's paint follow the ¼-px translation snap? (`bitmap_paint_snap`, x offsets 0 to 0.45 in steps of 0.05, scales 1 and 2, smoothed or not) | yes, in all four rows: offsets 0 to 0.10 give 0, 0.15 to 0.35 give 0.25, 0.40 and 0.45 give 0.50, and smoothed paint is resampled at the snapped position | paint stays unsnapped at scale 1 | the scale-1 exception is REFUTED. It was fitted to `acid-bitmap-fill` (6051 outliers without it, budget 6000), so something else in that test is off. Kept at landing; open lead, with this SWF as its fixture |
| tight quadratics under a non-uniform matrix (`acid-scale`) | not built | | open |
