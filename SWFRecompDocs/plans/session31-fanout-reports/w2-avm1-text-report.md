# w2-avm1-text: TextSnapshot selection, mixed style runs, SWF 5 byte strings

Base: `origin/master` `716d0d20`. The sweeps and the canary ran on `a6c2271e`; master then moved by one AVM2 commit, and the headline rows were rebuilt and re-run on top of it (all pass). Upstream mirrors: Ruffle `05ed8059a274`. Status: everything in the brief is implemented.
**The recompiler emission changed, so grade with `categories=full`.** Both CI modes apply (`ng_shared.c` and `action.c` are shared).

New files (on the branch; the patch is a `--binary` diff, so it carries the fixture SWFs too):

- `ruffle-tests/tests/swfs/regression/avm1_embed_mixed_style_v8/{test.swf,output.txt,test.toml,create_test_swf.py,avm1asm.py}`
- `ruffle-tests/tests/swfs/regression/avm1_embed_mixed_style_v15/{test.swf,output.txt,test.toml}`
- `ruffle-tests/tests/swfs/regression/avm1_embed_smalltext_textwidth_v6/{test.swf,output.txt,test.toml,make_variants.py}`
- `SWFRecompDocs/plans/session31-fanout-reports/w2-avm1-text-fixtures/` (two oracle probe generators and what our build prints for them)

**On the branch but not in the patch**, because other slots append to the same files: three rows at the end of
`ruffle-tests/tests/swfs/regression/README.md` and one entry at the end of `ruffle-tests/policy/RUFFLE_VS_FLASH_DIFFERENCES.md`. Copy both by hand.

## Verdicts

| item | verdict | flips |
|---|---|---|
| 1. TextSnapshot selection API | **GO, done** | `misc-ming.all/TextSnapshotTest` ruffle_matched → pass |
| 1b. drawn selection highlight | priced, not built (S-M, 0 flips) | none |
| 2. Per-run style skip, SWF 8 and below | **GO, done** | new fixtures `avm1_embed_mixed_style_v8`, `_v15` pass |
| 2b. `smalltext_on_v6` | **solved and landed** | new fixture `avm1_embed_smalltext_textwidth_v6` passes |
| 3. SWF 5 byte strings | **GO, done** | `actionscript.all/String-v5`, `XML-v5` ruffle_matched → pass |

No loss on any row measured.

## Before / after (same box, `--mode=graphics`, clean `a6c2271e` against the patch)

"Lines" counts diff lines (both sides) against the graded Flash golden.

| test | before | after |
|---|---|---|
| `from_gnash/misc-ming.all/TextSnapshotTest` | ruffle_matched, 162 lines (46 passed / 78 failed asserts) | **pass**, 0 (124 / 0) |
| `from_gnash/actionscript.all/String-v5` | ruffle_matched, 16 lines | **pass**, 0 |
| `from_gnash/actionscript.all/XML-v5` | ruffle_matched, 18 lines | **pass**, 0 |
| `regression/avm1_embed_mixed_style_v8` (new) | mismatch, 6 rows wrong | **pass** |
| `regression/avm1_embed_mixed_style_v15` (new) | pass | pass |
| `regression/avm1_embed_smalltext_textwidth_v6` (new) | mismatch, 22 rows wrong | **pass** |
| `from_gnash/misc-ming.all/EmbeddedFontTest` (the SWF 7 original) | pass | pass, same output |
| `from_gnash/misc-ming.all/TextSnapshotTest__fp9` | ruffle_matched, 162 lines | ruffle_matched, 24 lines |
| `from_gnash/actionscript.all/XML-v5__fp9` | output_mismatch | output_mismatch |
| `from_gnash/actionscript.all/ASnative-v5` | ruffle_matched | ruffle_matched, 2 lines now spelled as Flash does |

The `__fp9` rows are recordings of Flash Player 9 and cannot reach pass on FP32 behaviour: TextSnapshot's fp9 file prints
`FAILED: expected: 25.95 obtained: 25.95` (FP9's number formatting), and XML-v5's fp9 file has the old `XML.status` and
an old serialisation.

## Gates

| gate | result |
|---|---|
| Every SWF ≤ 5 row by header version (68 from_gnash, 55 avm1, 7 regression = 130), `--recompile`, A/B by output md5 | 127 identical. `String-v5` and `XML-v5` → pass; `ASnative-v5` output moved, status the same. **0 losses** |
| 168 other text rows (94 avm1, 40 regression, 18 from_gnash, 11 fonts, 5 text), `--recompile`, A/B by md5 and status | 167 identical; `TextSnapshotTest` → pass. **0 losses** |
| Render canary, 208 tests / 276 PNGs, `--recompile`, capture and compare | **276 identical, 0 differ**, no trace or image status change |
| No-graphics: the 6 rows with a status or fixture of their own above, plus `EmbeddedFontTest`, `swf5_encoding`, `form_loader_encoding_2`, `movieclip_gettextsnapshot` | all 10 pass |

- The A/B sweeps and the canary were built with `SWFRECOMP_OPT_LEVEL=-O0` on both legs, to save compile time; the headline rows and
  four neighbours were then run again at the default `-O2`. All passed. In that run
  `avm1_embed_smalltext_textwidth_v6` first produced no output, while a no-graphics run was regenerating the same test
  directory; alone it passes. I take that as the two runs colliding, but did not prove it.
- The sweeps were chosen by argument, not the full suites. `from_avmplus`, `from_shumway` traces, `avm2` traces and `visual` were
  only touched through the canary members.
- An earlier sweep of 129 SWF ≤ 5 rows on `dcdf7534` gave the same three moves.

## EXPECTED-FLIP LEDGER

Trace axis (graphics and no-graphics):

| row | from | to |
|---|---|---|
| `from_gnash/misc-ming.all/TextSnapshotTest` | ruffle_matched | pass |
| `from_gnash/actionscript.all/String-v5` | ruffle_matched | pass |
| `from_gnash/actionscript.all/XML-v5` | ruffle_matched | pass |
| `regression/avm1_embed_mixed_style_v8` | absent | pass |
| `regression/avm1_embed_mixed_style_v15` | absent | pass |
| `regression/avm1_embed_smalltext_textwidth_v6` | absent | pass |

Output may move without a status change: `ASnative-v5`, `TextSnapshotTest__fp9`, `XML-v5__fp9`. Pixel axis: **no expected flips.**

## Mechanism

Line numbers are in `SWFModernRuntime/src/actionmodern/action.c` unless another file is named.

### 1. TextSnapshot

- The recompiler emits one `tagTextRecordStyle(...)` per TEXTRECORD (`SWFRecomp/src/swf.cpp:3868`): font, height, colour and text
  matrix. `ng_shared.c:3066` keeps them sorted by text index. The same edit makes a TEXTRECORD without a font or colour keep the
  previous one's, as the SWF format says; those variables used to be uninitialised there.
- `textSnapshotCapture` (1718) records each static text's index range, placement matrix and selection slot. The slot is a trailing
  `ts_sel_id` in `DisplayObject`.
- `setSelected`, `getSelected`, `getSelectedText`, `getTextRunInfo` and `hitTestTextNearPos` (1830 to 2045) replace stubs.

Rules, all from the FP32 golden:

- The selection belongs to the static text. Every snapshot over it shares it, and taking a new snapshot clears it.
- `getSelected(a, b)` is true if any character in the range is selected. An empty range tests one character.
- `getTextRunInfo(a, b)` includes `b`. Its elements have no prototype.
- The box corners come from the font's own advance, ascent and descent, each rounded to a twip. They do not use the record's advance.
- Indexes are absolute across the snapshot, not per text.

Known limits: `setSelectColor` is still a stub (it has no visible effect without the highlight); a snapshot stops at about 4090
characters, as before; children copied by duplicating a clip share the original's selection slot.

**Highlight price.** Flash fills the box behind each selected glyph with the `setSelectColor` colour. The boxes (`tsGlyphInfo`) and the
flags exist, so the work is one fill per run of selected glyphs in the static-text draw path, under the glyphs, plus an invalidation
of cached bitmaps. S-M. No corpus row draws one, so it is worth 0 flips. It needs an FP32 screenshot first (default colour, gaps
between glyphs, blending). Nothing was built.

### 2. Mixed style runs

At SWF 8 and below a run finds only its exact (name, bold, italic) face.

- **Measuring**: `tf_drop_missing_runs` (65831) removes the characters of missing runs before `textWidth`, `autoSize`, `maxhscroll` and
  the `hscroll` clamp measure. Line breaks stay.
- **Drawing**: `actionIterateTextFieldGlyphs` (34610), `tf_ps_render_runs` (33067) and the static-field path give a missing run the font id
  `TF_RUN_FONT_NONE`. `tag.c` skips it in the wrap, measure and draw passes (8942, 9572, 9937).
- **Tag fields**: an html run gets no exemption for the field's own face (`tag Bld html` is 0 in the capture). The plain `text` path keeps
  the exemption (`tag Bld plain` is 62).
- I rendered the v8 fixture on both legs and looked: each row draws exactly the glyphs its width counts. There is no FP32
  screenshot of it yet (request 3).
- The comment on `NG_EMBED_STYLE_FALLBACK_MIN_SWF` now says the switch at SWF 9 is measured.

### 2b. `smalltext_on_v6`: two rules, and tf1 matched by accident

All 12 widths fit `trunc(plain width) + leftMargin + indent`:

| | tf1 | tf2 | tf3 | tf4 | tf5 | tf6 | tf7 | tf8 | tf9 | tf10 | tf11 | tf12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| no SmallText ceil (`off.lnx.txt`) | 43 | 72 | 214 | 144 | 172 | 181 | 229 | 206 | 137 | 91 | 79 | 79 |
| leftMargin + indent | 3 | 3 | 0 | 4 | 4 | 0 | 8 | 0 | 4 | 16 | 8 | 8 |
| FP32 at SWF 6 | 46 | 75 | 214 | 148 | 176 | 181 | 237 | 206 | 141 | 107 | 87 | 87 |

- The SmallText per-glyph ceil needs SWF 7. The wave-1 reading ("46 means SmallText alone decides") is **refuted**: 43 + 3 is also 46.
- At SWF 6 `textWidth` includes the left margin and the indent, but not the right margin.
- Landed in `computeTextFieldDimension` (65672) for embedded fonts, unwrapped text, SWF 6 and below. Not measured, so left alone:
  device fonts, wrapped text, `autoSize`. SWF 5 and below follow the SWF 6 rule by assumption.

### 3. SWF 5 byte strings

**How the golden spells a byte.** Bytes that form valid UTF-8 are printed as they are: the literal `C3 B6` prints `ö`
(String.as:758). The single byte `C5` prints `Å` in UTF-8 (`avm1/swf5_encoding`). Both hold if `trace` prints the raw bytes when they
are valid UTF-8 and decodes them as cp1252 when they are not.

Strings stay UTF-16 with one unit per byte (the cp1252 decoding, which is one to one), so `escape_c_string` did not need to change.
The conversion happens at the edges:

- `trace` (`traceTextToUtf8`, 41709) applies the rule above.
- `ord` and `charCodeAt` return the byte; `chr` keeps the low byte (`chr(865)` is `a`).
- `toUpperCase` / `toLowerCase` change ASCII letters only (golden lines ASnative.as:217 and 220).
- `XML.load` and `loadVariables` decode the file as cp1252 (`swf5_loaded_text_to_utf8`, `utils.c`). A UTF-8 BOM therefore becomes a text
  node before the root element. A file that is itself UTF-8 is converted twice, because `avm1/form_loader_encoding_2` shows Flash
  printing two characters for `C3 84` read from a file.
- `"" + fn` is `""` for a function without its own `valueOf` / `toString` (`swf5FunctionIsUndefined`, 39882; String.as:1095). The rule was
  already in `actionEquals2`, which now shares the helper.

Unverified: `XML.load`'s cp1252 step beyond the BOM, `fromCharCode` above 127 (left as it was), and how a text field shows a
two-byte string (request 2).

## New unclaimed leads

- `LoadVars.load` and `StyleSheet.load` called from SWF 5 code still read UTF-8. No row covers it.
- `TextField.textWidth` with margins at SWF 6 for device fonts: the same rule may hold. A device-font variant of `EmbeddedFontTest`
  would settle it.
- `ASnative-v5` is still ruffle_matched for unrelated reasons: `ASnative` calls for Date, String case, Stage and SharedObject return undefined.

## LOCAL ORACLE REQUESTS

`F` = `SWFRecompDocs/plans/session31-fanout-reports/w2-avm1-text-fixtures`, `A` = `ruffle-tests/tests/swfs/regression/avm1_embed_mixed_style_v8`
(for `avm1asm.py`). Our own output for the first two is next to the generators as `*.ours.txt`.

1. **FLASH, trace, 1 frame**: `python3 $F/make_textsnapshot_probe.py $A out/textsnapshot.swf`. Newlines of `getSelectedText(true)` with gaps,
   run info for a DefineText2 with alpha and for a text scaled by 2, and `hitTestTextNearPos` hits. A match can become a fixture as is.
2. **FLASH, trace plus a screenshot, 12 frames**: `mkdir -p out/b5 && python3 $F/make_swf5_bytes_probe.py $A out/b5`. Run `out/b5/test.swf`
   with its `.txt` and `.xml` files beside it. If "E xml utf8" prints `ö€`, `XML.load` keeps raw bytes: drop the second conversion for
   XML only. The screenshot shows whether a text field draws `C3 B6` as one character or two.
3. **FLASH, screenshot, frame 1**: `regression/avm1_embed_mixed_style_v8/test.swf`. Confirms that missing runs draw nothing and that the runs
   after them move left. It can then get an `[image_comparisons]` block.
