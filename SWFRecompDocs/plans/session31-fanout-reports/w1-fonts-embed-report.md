# s31 w1-fonts-embed: embedded-font lookup uses FontInfo styles, and SWF 8 movies match the exact style only

**New files** (all under `SWFRecompDocs/plans/session31-fanout-reports/`; no new source files, no new `regression/` fixture):
- `w1-fonts-embed-report.md`, `w1-fonts-embed.patch`
- `w1-fonts-embed-fixtures/`: `README.md` (build commands), `make_variants.py`, `make_atomcount_probe.py`,
  `mixed_style_runs/{create_test_swf.py,avm1asm.py,test.toml}`. These are generators only; SWFs are gitignored there.

## Verdicts

| item | verdict |
|---|---|
| `fonts/embed_name_font_info_brute_force` | **GO, landed: output_mismatch 561/801 → pass 801/801** |
| `fonts/embed_name_font_info_priority` | **GO, landed: output_mismatch 6/10 → pass 10/10** |
| Rider: `atomCount` counts code points | **GO, landed** (no graded row changes; Flash check is request 3) |
| Rider: one shared version gate for the DF2 render advance and `textWidth` | **NO-GO, premise refuted by FP32 captures already in the history repo** (below) |

## EXPECTED-FLIP LEDGER

| axis | test | before → after |
|---|---|---|
| trace | `fonts/embed_name_font_info_brute_force` | output_mismatch → **pass** |
| trace | `fonts/embed_name_font_info_priority` | output_mismatch → **pass** |
| trace | everything else | no change |
| pixels | (none) | no pixel row moves |

`fonts` is in the CI `misc` group, so grade with `categories=full`. No no-graphics-only code is touched.
Upstream marks the brute-force row `known_failure` (Ruffle fails 264 lines). FP32 matches both goldens exactly
(`pre-launch-oracles/new-rows-fp32/verdicts.txt`), so these are Flash passes, not `ruffle_matched`.

## The rule (decoded from the golden; a 10-line model of rules 1–5 reproduces all 800 measured lines)

1. A name is registered under the key (name, bold, italic), in tag order. The first registration of a key wins.
2. DefineFont2/3 uses its own style flags. DefineFont v1 has none and takes those of its DefineFontInfo/2 tag.
   DefineFontInfo and DefineFontInfo2 behave the same.
3. The key is registered at the *Info* tag, so DefineFont, DefineFont2, DefineFontInfo (order `c`) lets DefineFont2 win.
4. A DefineFont v1 face that wins its key measures 0, because it has no advances.
5. **In this SWF 8 movie there is no fallback to another style.** `d_r` (regular only) gives 40 / 0 / 0 / 0.
6. TextFormat and htmlText requests give the same answer on every line.

**Rule 5 is attributed to the SWF version by elimination.** The VM and the font tag are ruled out: `fonts/embed_name_lookup` is also AVM1, also uses
DefineFont2 and DefineFont3, but is SWF 15. FP32 gives 40 there for a bold request on regular-only names (`AB (bold)`), so it
falls back. `fonts/embed_matching/fallback_preferences` (AVM2, SWF 15) falls back too. No local row requests an
absent style between SWF 9 and 14 against a Flash golden. The patch therefore changes only SWF ≤ 8, the side FP32
measured, and the exact edge is oracle request 1.

Upstream's fix `6dae69f54` implements only rules 1–4. It passes the priority row but not the brute-force row.

## What changed

- **`SWFRecomp/src/swf.cpp`, DefineFontInfo/2 case:** passes the tag's bold (0x02) and italic (0x04) flags to `tagRegisterFontName`.
- **`ng_shared.c` `tagRegisterFontName`:** two new arguments. They are used only when the id is not a DefineFont2/3 face.
- **`ng_shared.c` `ng_embeddedFontStyleMissing` (new):** 1 when SWF < `NG_EMBED_STYLE_FALLBACK_MIN_SWF` (9) and the
  name exists only in another style. ExportAssets names have no style key, so they never miss.
- **`action.c`, three new static functions:** `tf_note_font_style`, `tf_font_style_missing`, `tf_runs_font_style_missing`. They are
  called at the five sites that store `_tf_fontId`: `tfRebuildFromHtml`, `tf_snf_apply_pending`, `actionSetMember`
  (htmlText), and `actionCallMethod` `setTextFormat` / `setNewTextFormat`.
- **`action.c` `tf_embedded_font_missing`:** also returns 1 when the field's stored format misses. It already drives
  `textWidth`/`textHeight` = 0, autoSize and "draw nothing".
- **`RUFFLE_VS_FLASH_DIFFERENCES.md`:** one entry at EOF for rule 5.

Deliberate limits, so that Flash-visible text is not blanked on weak evidence:
- Fields without `embedFonts` keep their old lookup.
- A tag field's own face is found by id. A format that does not say "bold" never makes a bold-only tag face a miss.
- A field with several styles counts as missing only if **every** run with text misses, and `setTextFormat` with a
  range never marks the field. In both cases a missing run still draws in the fallback style. By rule 5 Flash
  should omit that run; oracle request 2 checks it.

## Gate

Same box, clean `origin/master` (`f5e4b8a4`) in a second worktree vs the patch, `--mode=graphics --recompile`. Each row
compares status, matching-line count, the md5 of the full actual trace, and the md5 of every rendered PNG.

**703 rows: 701 identical, 2 moved, and those are the two target rows.** 163 actual renders on 93 rows: all md5-identical.
`fonts/embed_matching/fallback_preferences` fails its image check on both legs with 4155 outliers, the same count as the CI
baseline run, so that failure predates this patch. Our render of it is byte-identical to CI's actual PNG, so this box renders like CI on that row.
Clean master: 482 pass, 148 ruffle_matched, 73 output_mismatch. Patched: 484 / 148 / 71. The 703 are 567 tests plus the 136
`<test>__<variant>` rows of the gnash tests among them.

The `atomCount` rider was added after this run. It touches one AVM2 getter; its own checks are under Riders.

- **What the set covers:**
  - every `fonts/`, `text/`, `visual/edittext/` and `visual/fonts/` row;
  - every avm1, avm2, gnash, shumway, visual, text and regression row whose SWF has a DefineFont2/3 with glyphs and a
    DefineEditText with UseOutlines (462 rows, found by tag scan);
  - every AVM1 SWF ≤ 8 font row that can reach the new code (htmlText, TextFormat, styleSheet, or a static html field);
  - gnash TextField, TextFormat and TextFieldHTML v5–v8, whose font is in the sibling `Dejagnu.swf`;
  - the text members of the render canary, and the `regression/*text*` rows.
- **Recompiler output:** compared for all 640 local SWFs that contain a font tag. 637 are byte-identical. The other
  three are the SWFs with an effective FontInfo tag: the two target rows and `fonts/embed_name_lookup`, which still passes 242/242.
- **Not run:** the non-text members of the render canary, and no-graphics mode.

## Riders

**`atomCount`: landed.** `avm2_text.c` `tl_get_atom_count` (new) returns the atom index one past the line's last code unit, using
the existing `tl_atom_index_of`. That function matches the FP32 golden `avm2/textline_atom_index_at_char_index`, where a
surrogate pair is one atom. The `atomcount` probe prints 3 for `A😀B` (4 before) and is unchanged on its other lines. It
is derived from that golden, not measured directly. Checked on the patched tree: `textline_atom_index_at_char_index` pass,
`textline_raw_text_length` pass, and `textblock_recreateline` (the only corpus test that reads `atomCount`) stays ruffle_matched at 42 of 178 lines, as in the CI baseline.

**Shared version gate: refuted.** The two rules have different switches in Flash:
- Render at LOW: `swfver_ceil_probe` (s30 `w2b-lowq-text-fixtures/FP32_ANSWERS.md` §1) ceils from SWF 7, and clearing the SmallText bit changes nothing.
- `textWidth`: `embeddedfont_smalltext_probe` (s30 `w1-local-oracles/w1-rm-avm1-gnash/README.md` §2), a SWF 7 file, ceils only
  with SmallText set.

A shared gate would break one of them. Reopen only for the unmeasured half, whether the metric ceil also needs SWF 7 (request 4).

## Unfinished, with completion mechanism

- **Where between SWF 9 and 15 the fallback starts:** request 1, then set `NG_EMBED_STYLE_FALLBACK_MIN_SWF`.
- **Fields mixing found and missing styles (SWF ≤ 8):** request 2. If Flash omits the missing run, the width sum and the
  glyph walk (`actionIterateTextFieldGlyphs`, the `ng_findEmbeddedFontId` call per run) need a per-run "skip" state.
- **No `regression/` fixture:** `mixed_style_runs` becomes one once request 2 gives it a Flash golden.

## New unclaimed leads

- **AVM2 ignores FontInfo names.** `find_embedded_font` (`avm2_text.c`) reads only the DefineFont2/3 own names, while Ruffle
  registers FontInfo names for both VMs. No local AVM2 SWF has a FontInfo tag, so nothing grades it (S, no yield).
- **`TextFormat.getTextExtent`** still uses `ng_findFontIdByName`, which ignores style, FontInfo names and exports.

## LOCAL ORACLE REQUESTS

Build commands are in `w1-fonts-embed-fixtures/README.md`. All are traces, 1 tick, direct mode, LNX.

1. **FLASH: `brute_v9` … `v15`.** Compare the `d_*` lines: `d_r TextFormat bold` is 0 with exact matching and 40 with
   fallback. The first version that prints 40 is the edge.
2. **FLASH: `mixed_v8.swf` and `mixed_v15.swf`.** Needed: the whole trace. Key lines at SWF 8: `<b>II</b>II`, `II<b>II</b>`,
   `range 0-2 bold`, `tag Bld html`, `tag Bld, format without bold`. The font is hand-built, so first check that `Reg` is
   non-zero, which shows Flash accepts it. Ours: at SWF 15 every line is 62. At SWF 8 every line is 62 except
   `Reg bold`, `Bld`, `<b>IIII</b>` and `whole bold`, which are 0. `tag Reg html bold` (a tag field whose own initial html is
   all bold) is 62 in ours because no script format is stored; by rule 5 Flash may print 0.
3. **FLASH: `atomcount.swf`.** Needed: the `No line break` line. Its label still says `rawTextLength=`, but it prints `atomCount`.
   Expected 3 for `A😀B` (4 UTF-16 units).
4. **FLASH: `smalltext_on_v6.swf`, 30 frames.** Compare the `textWidth` lines with `on.lnx.txt` and `off.lnx.txt`: 46 for `tf1`
   means SmallText alone decides, 43 means the metric also needs SWF 7.

Upstream corpus and Ruffle source: `3e5914c74`.
