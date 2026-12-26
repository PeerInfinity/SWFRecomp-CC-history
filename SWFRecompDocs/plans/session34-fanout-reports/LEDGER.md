# Session 34: ledger of expected changes

Baseline: graphics run `51879825415`, no-graphics `51879827536`, code `ecd4d7731`: trace 5,421 pass / 81 ruffle_matched / 75 failing of 5,577; pixels 870 pass / 41 fail / 9 ignored.

| # | Landing | Trace | Pixels | Checked here before the commit |
|---|---|---|---|---|
| 0 | `0a73f053a`: five root pictures | no change | five rows measured against new pictures, all pass | the five rows |
| 1 | `w1-curve-steps` | +5 new rows, all pass | +5 new rows, pass and exact; 13 rows and four root rows closer; no verdict changes | 19 rows with pictures: every number as in the report; browser link |
| 2 | `w1-mouse-rest` | +4 new rows, all pass, both modes | no change (`avm1/mouse_events_visible_enabled` keeps its 3,610) | 12 mouse rows in graphics, 10 in no-graphics; the four goldens equal the captures; browser link |
| 3 | `w1-font-ramp` | +7 new rows, pass | +7 new rows, pass; no verdict changes; `duplicate_font` 8,292 to 8,079 against its golden, `sprite_with_frames` 3,983 to 3 (before #5) | 14 rows: every number as in the report |
| 4 | `w1-avm1-names` | +16 new rows, pass | none | combined check of #3 to #6 |
| 5 | `w1-text-ties` | +6 new rows, pass | +6 new rows, pass; acid rows closer; `sprite_with_frames` further from its golden, which shows HIGH | the same |
| 6 | `w1-pixel-small` | +15 new rows, pass | +15 new rows, pass; `edittext_selection_color` and `bitmapbuttons` further away by 1 or 2 levels, inside their limits | the same |
| 7 | `70ac28bc0`: three expected pictures replaced by Flash's (`flash_fixes` 213 to 216) | none | `acid-text` fail to pass (0 off); `acid-chars` (3 channels, by 1) and `duplicate_font` (84 channels) stay failing | the three rows |
| 8 | `8bffd1d6b`: mouse inside a canvas's border, padding and scaling (`w1-button-events` item 1) | none | none (browser only) | browser link |
| 9 | `6b6307ab5`: `w1-browser-exact`, off by default | none | none | 8 picture rows pass; no browser link of this exact tree yet (Snake built from it plus the button prototype) |

Merge of #5 and #6 in `lqa_glyph`: the place of the text object is `flash_text_place` of #6 at both qualities; #6's 1/8 px for fields with zones at LOW is dropped, because its one witness (`sprite_with_frames`) has a golden drawn at HIGH.

Leads for wave 2: static text and fields ignore the colour transform they are placed with, and a DefineText with two colours is drawn in one (found by #3 and #6); ALPHA and ERASE children with an alpha of their own (#6); the sum after a filter follows Flash's repaint rectangles (#6); `acid-text-x`, large "pixel" text (#5); goldens of `acid-text`, `acid-chars`, `duplicate_font` that are not Flash's (`flash_fixes`); origin of the golden of `sprite_with_frames`: FP32 draws no green square, neither under the wrapper nor as the root.

Limits lowered by #1 (look for a sibling's change first if one goes red by a few channels): table in `w1-curve-steps-report.md`.

For closeout: register §1b (curve steps up to version 12) is closed by #1; the playbook can say how the fixed point works (points 16.16, steps 8.24, each cut down).

Interim CI #1: run `51911466002`, graphics, `categories=full`, `images=true`, code `6b6307ab5` (landings 0 to 9). No no-graphics leg: none of them touches no-graphics-only code.

More leads for wave 2: a mouse release outside the canvas is never heard, `onMouseWheel` never fires in browsers, the origin of an AVM2 frame rectangle is not added to the mouse, `verify_output.py --wasm` does not link for AVM1, order of keys and mouse within one gap (`w1-button-events`); still scenes built again each frame, `cm_unfold` without a limit, text lines 1 px low in `avm1_text_zones_static` in browser builds (`w1-browser-exact`); near-equal fonts, ties at LOW, side and top edges of fields (`w1-text-ties`); `super` on clips and variables of placed fields (`w1-avm1-names`); a strip tie at LOW and morph leftovers (`w1-curve-steps`).

## Interim CI #1 graded (`51911466002`, results commit `4c80e3a0c`)

- **Trace: 5,474 pass / 81 / 75 of 5,630.** 53 new rows, all pass (5 + 4 + 7 + 16 + 6 + 15, as in rows 1 to 6). No other move.
- **Pictures: 904 pass / 40 fail / 9 ignored of 953.** 33 new, all pass; `acid-text` fail to pass with 0 off (row 7). No other verdict changed. 18 rows are closer to their golden or exact.
- Farther from their golden, all unchanged in verdict: `avm2/away3d_advanced_shallow_water_demo` 3,612 to 3,682 and `acid-text-6/frame5` 276 to 447 (both named in the font report: a misplaced line; a golden with only 0 and 255, which is not how Flash draws "advanced" text); `avm1_turned_widths_high` 255 to 258 and `lowq_static_text` 2,271 to 2,277 (one or two pixels).
- Flash fixes: 216 applied, none stale or taken over upstream. No new upstream rows.

| # | Landing | Trace | Pixels | Checked here before the commit |
|---|---|---|---|---|
| 10 | `w2-text-colour` | +6 new rows, pass, both modes | +6 new rows, pass; rows with tinted or faded text, a text of several colours or a tinted AVM2 object with a filter may come closer | the six rows and three older ones, numbers as in the report; browser link (`9255b79e7`). Four of the six new rows without graphics: pass |
| 11 | `w2-group-alpha` | +18 new rows, pass | +18 new rows, pass; `avm1_nested_blend_crop_{low,high}` pass to pass, exact now (0 off); no other verdict change expected | the 20 rows and three neighbours, numbers as in the report; `from_shumway/acid/acid-mask` and `acid-blend-2` (0 off); two rows without graphics; browser link (`7cdcd1d28`). `avm1_child_places_high` needs 11 s of the 30 s limit on a box with load 14, and ran out of time once beside three others: watch it in CI |
| 12 | `w2-browser-input` | no row moves | no row moves | 12 mouse and wheel rows in both modes; both hosts of `docs/recompiler` build (the AVM2 one did not on the master before); Flash's answer to its question agrees (`wave-2-captures/w2-browser-input/README.md`); `38475b7f0`. The probe in a browser: 62 of 64; the other two are one drag within one slow frame, which the button prototype repairs |

Wave 2 is delivered. `w2-browser-text` is not landed: it conflicts with row 11 in the scene code, slot `w3-scene-merge` brings it onto master.

## Interim CI #2: `51924604213` (graphics, full, images, `38475b7f0`), rows 10 to 12

- **Trace: 5,498 pass / 81 / 75 of 5,654.** 24 new rows (6 + 18), all pass; no other move.
- **Pictures: 928 pass / 40 fail / 9 ignored of 977.** 24 new, all pass with the numbers of the reports; `avm1_nested_blend_crop_{low,high}` 264 and 343 to 0. No other picture changed by a single channel.
- **`WASM link-smoke` failed**: row 11 calls `renderer_group_ground` in `tag.c` outside `#ifndef NO_GRAPHICS`. GCC only warns, so native no-graphics builds were green; the browser compiler refuses it. Only `build_test.sh trace_swf_4 wasm` shows it: **check both browser modes of a landing that adds a renderer call.**

| # | Landing | Trace | Pixels | Checked here before the commit |
|---|---|---|---|---|
| 13 | `02e6539d7`: `w3-mouse-speed`, and the repair of the trace WASM build | no row moves | no row moves | 27 `regression` and 11 `avm1` rows in both modes; both browser modes link |
| 14 | `e2cfdb219`: a button acts at the mouse event in browser builds (`w1-button-events`, `w2-browser-input` prototype), mode 1 by default. ⚖ the maintainer 2026-12-26 (liaison-26's transcript, uuid `8d8a2215`) | no row moves | no row moves | 28 `regression`, 13 `avm1`, 3 `avm2` mouse rows in both modes. The mode without graphics did not link at first: two helpers are not in it; guarded |
| 15 | `63a572fcf`: `w3-script-clips` | +10 new rows, pass | +10 new rows, pass; `avm1_scripted_child_alpha_{low,high}` pass to pass, 0 off | with 16, on one tree: 40 rows with pictures and 8 without graphics, every number as in the reports; both browser modes link |
| 16 | `519b70dc5`: `w3-text-edges` | +17 new rows, pass | +17 new rows, pass; six `text_cxform` rows, `avm2_text_high`, `acid-textfield-scroll`, `text/auto_size/{height,return,width}` closer, pass to pass; `acid-text-6` 42 to 18 and 447 to 360, still failing; `visual/filters/bevel_*`, `glow_with_alpha_strength` 6 channels closer | see 15 |

CI on rows 13 to 16: graphics (images) `51937965572` or `51937963465`, no-graphics the other, both `categories=full`, code `519b70dc5`.

| # | Landing | Trace | Pixels | Checked here before the commit |
|---|---|---|---|---|
| 17 | `a5ba2aa05`: `w3-scene-merge` (with `w2-browser-text`), browser builds only; the limit of `avm1_child_places_low` lowered to its count | no row moves | no row moves | 25 rows with pictures, every number inside its limit; both browser modes link; N timed and looked at on a real GPU (`gpu-timing-2026-12-25/README.md`, third window) |

## FINAL runs

Graphics `51947942400` (full, images), no-graphics `51947957017` (full), code `a5ba2aa05`. Expected: rows 13 to 17 on interim 2, so 27 new rows, all pass, on both axes.

**Rows 13 to 16, no-graphics `51937965572` (results `20e16ecb1`): 5,523 pass / 81 / 77 of 5,681.** Against `91e749ca3` 104 new rows, all pass; no other move.

**Rows 13 to 16, graphics `51937963465`: no grade.** Shard 25 lost its runner in the Gnash step (95 minutes, GitHub ended it as failed; the other 29 shards were green). The same Gnash rows run here in graphics: 16 rows, nothing hangs, all with their committed status. The run was cancelled before it could publish results without those rows; the FINAL graphics run grades rows 13 to 17 together.

**FINAL graded (2026-12-26): graphics `51947942400` (results `93837ee87`): 5,525 pass / 81 / 75 of 5,681, pictures 955 / 40. No-graphics `51947957017` (results `0ac21bb58`): 5,523 / 81 / 77.** Against interim 2: 27 new rows, all pass on both axes; no other status moves. Against s33's final: 104 new rows, all pass; `acid-text` from fail to pass in pictures; nothing from pass to fail. State documents: `e1a90caec`. Pages deploy `51948041380` (`a5ba2aa05`).

**Branches deleted at closeout** (all archived here, 0 NEW / 0 CHANGED; every file they add is on master):

-` `81b5e6392 fanout/w1-avm1-names
-` `507689116 fanout/w1-browser-exact
-` `0555e5bb5 fanout/w1-button-events
-` `a0fbc8c59 fanout/w1-curve-steps
-` `fe0ee0ba2 fanout/w1-font-ramp
-` `81d0bc22d fanout/w1-mouse-rest
-` `6e2b52a29 fanout/w1-pixel-small
-` `68bdef197 fanout/w1-text-ties
-` `1166d81ff fanout/w2-browser-input
-` `244c76ea5 fanout/w2-browser-text
-` `db459b474 fanout/w2-group-alpha
-` `938f7e83c fanout/w2-text-colour
-` `9f10f58c0 fanout/w3-mouse-speed
-` `4a5f68be6 fanout/w3-scene-merge
-` `9a0c892ec fanout/w3-script-clips
-` `cb16f101b fanout/w3-text-edges
