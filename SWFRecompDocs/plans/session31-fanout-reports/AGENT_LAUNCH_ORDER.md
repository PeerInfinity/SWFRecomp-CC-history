# Session 31: worker launch order / id map

Cloud-first: every slot is a cloud session in env "SWFRecomp fan-out", Opus, delivering on `fanout/<slug>`. Coordinator `s31-coordinator` is local
(merge, CI dispatch, results accounting, Flash oracle). Brief: `s31-coordinator-prompt.md`.

## Coordinator pre-wave-1 (2026-12-23)

- Baseline run `51429328803` (graphics, full, images) dispatched at `48f6ca597` before any landing.
- FP32 over all 155 new tests + 12 drifted ones: `pre-launch-oracles/new-rows-fp32/verdicts.txt`. 126 goldens exact (`avm2/displayobject_globaltolocal`
  is exact only UNPINNED, so 127). The rest need a localhost server, a preloaded `.sol`, mouse input or per-variant runs.
- FP32 images over the 26 new or changed image rows: `pre-launch-oracles/upstream-images-fp32/` (Linux draw(); every gradeable new golden is exact apart from
  `acid-scale`, within its tolerance, and `pixelbender_ordered_dither` / `mouse_events_visible_enabled`, which this capture mode does not reproduce).
- The 3 STALE flash_fixes are RETIRED (`f5e4b8a4d`): upstream now ships FP32 HIGH goldens for those rows (and for `avm2_button`). flash_fixes 98 → 95.
- **Harness gap found:** `verify_output.py` ignores `[shared_objects]` in `test.toml` (23 tests) → slot w1-shared-objects.
- New failing rows: 91 (`wave1-new-failing.txt`).

## Wave 1 (cloud)

| # | slug | kind | session id / outcome |
|---|---|---|---|
| 1 | w1-avm1-amf0 | IMPL | session_018CoDi6xfHDFj3HizS3hTDd; landed `0d4c9e000` |
| 2 | w1-shared-objects | IMPL | session_018CoDi478vKFGrEZ7pwWzAR; landed |
| 3 | w1-avm1-lazy-proto | IMPL | session_018CoDi7JyQBNfTZguUV5JVc; landed `a6c2271e3` |
| 4 | w1-net-fileref | IMPL | session_018CoDi7VmndfktnTgSV4ZNQ; landed |
| 5 | w1-bitmap-filters | IMPL | session_018CoDi864JZ4KXUMhTMUyVB; landed `da30de592` |
| 6 | w1-avm2-transform | IMPL | session_018CoDi5dCxWvzDETAEYj2q1; landed |
| 7 | w1-avm2-classes | IMPL | session_018CoDi3p7EeySRHpYJWDDn1; landed `dcdf7534c` |
| 8 | w1-avm2-lifecycle | IMPL | session_018CoDi3V1Y1FHrZcv8Citdd; landed `da5017eeb` |
| 9 | w1-fonts-embed | IMPL | session_018CoDi6K7oEZE6tLo8gVqKZ; landed |
| 10 | w1-rm-avm1-gnash | diagnosis | session_018CoDi6THSLq4Phic9HdpeG; landed |
| 11 | w1-version-gating | diagnosis | session_018CoDi49wrH84YXaez1vq3N; delivered; lands in wave 2 (w2-version-gating-land) |
| 12 | w1-exec-order | diagnosis | session_018CoDi3P2sRQPoPgAgbCdS5; landed `99162544a` |
| 13 | w1-lowq-pixels | diagnosis | session_018CoDi6iD7Nor1Zjrq8YXBL; landed `3c688e8a5` |

## Wave 2 (cloud, implementation; base `dcdf7534c`, launched 2026-12-23 by `s31-coordinator-2`)

| # | slug | session id / outcome |
|---|---|---|
| 14 | w2-init-action-order | session_018CoDi3wh9LTCr4sP6UGqDV; landed `d9e2d5856` |
| 15 | w2-high-sample-bias | session_018CoDi7H2pH1vW4VzB6D2Ar; landed `662097b285` |
| 16 | w2-avm1-rows | session_018CoDi72f8jdJpQE6gF9Rzz; landed `c912f2536` |
| 17 | w2-avm1-text | session_018CoDi7fj5T19PiAyWzNxAN; landed `37c72eed3` |
| 18 | w2-avm2-display | session_018CoDi3uPF4Y2hhunECy1Ec |
| 19 | w2-avm2-core | session_018CoDi6sGpk4SRbvQtXWaYe; landed `716d0d201` |
| 20 | w2-avm2-text | session_018CoDi7D8up6hRniGns4eyj; landed `98b040a6f` |
| 21 | w2-version-gating-land | session_018CoDi5jRWg3sBjtFbfLsab (base `a6c2271e3`) |

## Wave 3 (cloud, implementation)

| # | slug | session id / outcome |
|---|---|---|
| 22 | w3-oracle-followups | session_018CoDi7bcmQZL1ZZbwjEUNA (base `d9e2d5856`); landed `014ae219a` |
| 23 | w3-low-residues | session_018CoDi6gUh99DWvkvpRvp6b (base `e0f9142bf`); landed `25c40b654` |
| 24 | w3-high-residues | session_018CoDi7SpSWy37mB2ENMM8E (base `e0f9142bf`); delivered, NOT landed: its sampler was fitted to a LOW golden (`w3-local-oracles/minified-bitmap/README.md`). Same session redoes it as `w3-minified-bitmaps` (row 26) |
| 25 | w3-avm2-display-followups | session_018CoDi5CVfNsDJZCauZvnC9 (base `28748fbfa`); landed `6c04945a8` |
| 26 | w3-minified-bitmaps | session_018CoDi7SpSWy37mB2ENMM8E, by message (base `301c80c61`) ; delivers on `fanout/w3-high-residues`; landed `250ef9a68` |
| 27 | w3-avm2-3d-strokes | session_018CoDi5CVfNsDJZCauZvnC9, by message (base `61a842cc6`); delivers on `fanout/w3-avm2-display-followups`; landed `06a6f0c45` |
| 28 | w3-bitmap-objects | session_018CoDi7SpSWy37mB2ENMM8E, by message (base: master after w3-minified-bitmaps lands); delivers on `fanout/w3-high-residues`; landed `19bf231ed` |
| 29 | w3-3d-queries | session_018CoDi5CVfNsDJZCauZvnC9, by message (base: master after row 27); delivers on `fanout/w3-avm2-display-followups`; landed `da3470847` |
| 30 | w3-low-curves | session_018CoDi6gUh99DWvkvpRvp6b, by message; delivers on `fanout/w3-low-residues`; landed `4ac92a155` |
| 31 | w3-attach-bitmap | session_018CoDi7SpSWy37mB2ENMM8E, by message; delivers on `fanout/w3-high-residues`; landed `95cf7c04b` |

## Local one-task sessions

- Browser ladder #1 `browser-replace-setname`: launched 2026-12-23 (brief `browser-replace-setname-prompt.md`), cwd verified. Done: `9c67478dc`, `a9b5c1748` (browser only), and its branch landed as `878a06fc1`.
- Browser ladder #2 `browser-load-slot`: launched 2026-12-23 (brief `browser-load-slot-prompt.md`). Done: `f4720425d` (browser only) and its branch `c98bbca66`.
- Browser ladder #3 `browser-root-wrap`: launched 2026-12-23 (brief `browser-root-wrap-prompt.md`). Done: `95b8dc072` (browser only) and the gate inventory `c91f7a433`: 32 gates open, the ladder goes on.
- Browser ladder #4 `browser-text-and-pumps`: launched 2026-12-23 (brief `browser-text-and-pumps-prompt.md`). Done: `c837f7c86` (browser) and `6f5746cb6` (native, landed by the coordinator).
- Browser ladder #5 `browser-loaded-movies`: launched 2026-12-24 (brief `browser-loaded-movies-prompt.md`).

## Grading runs

| run | code | trace | pixels | no-graphics |
|---|---|---|---|---|
| `51429328803` BASELINE (G full images) | `48f6ca597` | results `3bd8d56c4`: 5,200 rows, 4,802 pass + 210 rm + 188 failing. No code change since the last run, so every move is drift: `avm2/allow_networking` (+`__internal`), `get_qualified_class_name`, `get_qualified_super_class_name` pass → mm; `global_instance_decls`, `matrix_accuracy_test1__fp9` mm → rm. 117 rows new to master (34 pass, 9 rm, 74 mm) | 578 pass / 150 fail over all comparisons (566 / 135 on the previous run's set); drift: acid-child ×2, acid-clip-3 ×2 → pass, `acid-image`, `cache_as_bitmap/avm2_button` → fail (goldens now FP32 HIGH); 28 new comparisons incl. the `swf` suite (15 fail, 8 of them AIR variants we cannot run yet) | canary `50600014282`; mode diffs `audio/aac`, `avm2/audio_computespectrum` only |
| `51449751016` INTERIM 1 (G full images) | `12953aa24` | results `37e86dcf6` (after a shard 12 rerun): 5,210 rows, 4,846 pass + 195 rm + 169 failing. Exactly the ledger: 19 mismatch and 15 rm rows to pass, 10 new rows pass, 0 losses | 578 pass / 150 fail, 0 moves of any kind | not run |
| `51462133614` / `51462153452` INTERIM 2 (G full images / NG full) | `0d4c9e000` | results `dd4d98e80`: 5,211 rows, 4,908 pass + 188 rm + 115 failing. Exactly the ledger: 62 rows to pass, 2 to rm, 1 new row, the priced loss `action_execution_order_test__fp9` | 583 pass / 145 fail: the 5 ledger rows, 0 losses; 13 failing comparisons closer, 2 farther (`style_changes_in_html`, `acid-image`) | results `b7c7065fd`: 5,211 rows, 4,906 pass + 188 rm + 117 failing. Exactly the ledger: 62 rows to pass, 2 to rm, 1 new row, and the one priced loss `action_execution_order_test__fp9` |
| `51467922548` / `51467926570` INTERIM 3 (G full / NG full) | `a6c2271e3` | results `b3310c9b0`: 5,214 rows, 4,946 pass + 175 rm + 93 failing. Exactly the corrected ledger, same moves as no-graphics | not run | results `0d232203c`: 5,214 rows, 4,944 pass + 175 rm + 95 failing. Exactly the corrected ledger: 27 mismatch and 13 rm rows to pass, 3 new rows, and the 5 `avm2/all_classes/display` losses that `716d0d201` repairs |
| `51485879085` / `51485882638` INTERIM 4 (G full images / NG full) | `662097b28` | results `802f1ea44`: 5,221 rows, 4,985 pass + 152 rm + 84 failing. Exactly the ledger: 23 rm and 9 mismatch rows to pass, 7 new rows, 0 losses | 583 pass / 145 fail, no flips; new `avm1_lines_in_open_fill` passes; failing comparisons: 7 closer (`acid-mask` by a third, `acid-image` 757 to 452), `acid-scale` 44 to 45 and `stage3d_fractal` slightly farther | results `24b73caa1`: 5,221 rows, 4,983 pass + 152 rm + 86 failing, same moves as graphics; only the two usual audio rows differ between modes |
| `51508563979` INTERIM 5 (G full images) | `28748fbfa` | results `a089fa873`: 5,235 rows, 5,004 pass + 147 rm + 84 failing. Exactly the ledger: 5 rm rows to pass, 14 new rows, 0 losses | 585 pass / 144 fail: `blur_quality` to pass, 0 losses; closer: `symbol_class_conflict` 5,022 to 449, `away3d_advanced_shallow_water_demo` 1.33M to 1.06M | not run |
| `51522882586` INTERIM 6 (G full images) | `4335a51eb` | results `b4112ff3d`: 5,262 rows, 5,031 pass + 147 rm + 84 failing. Exactly the ledger: 27 new rows, all pass, no existing row moves | 587 pass / 144 fail: 2 new images pass, 0 lost. Three excess counts moved over 5%: `graphics_simple_shapes` 116 to 106, `mouse_pick_dobj_mask` 102 to 96, `loader_events` 124 to 132 (golden not Flash), as priced |
| `51544458697` INTERIM 7 (G full images) | `da3470847` | results `282d3c438`: 5,287 rows, 5,057 pass + 147 rm + 83 failing. Exactly the ledger: 25 new rows, all pass; `bitmap_data_thorough/pixelDissolve` mismatch to pass; 0 losses | 601 pass / 143 fail: 13 new images pass, `acid-large` to pass, 0 lost. `acid-blend` and `acid-color-0` excess grow, as priced (closer to FP32 LOW) |
| `51555239207` / `51555266484` INTERIM 8 (G full images / NG full) | `d1d5ee7ae` | G results `ce8f1c4ff`: 5,289 rows, 5,059 pass + 147 rm + 83 failing. Exactly the ledger: 2 new rows, both pass; 0 losses. NG results `48735e7f6`: 5,057 + 147 + 85; differs from G only by `audio/aac` and `avm2/audio_computespectrum`, 0 losses since interim 4 | 616 pass / 130 fail: 13 to pass (12 LOW paths, `BeginBitmapFill`), 2 new pass, 0 lost |
| `51580925053` / `51580929727` **INTERIM 9 = FINAL** (G full images / NG full) | `4ac92a155` | G results `a8e8fc22b`: 5,294 rows, 5,064 pass + 147 rm + 83 failing. Exactly the ledger: 5 new rows, all pass; 0 losses. NG results `5dbd369de`: 5,062 + 147 + 85, same moves; differs from G only by `audio/aac` and `avm2/audio_computespectrum` | 621 pass / 129 fail: `displayobject_mask` to pass, 4 new pass, 0 lost; failing comparisons 29 closer, 3 farther (priced) |

## Pruned worker branches

Every `fanout/*` branch was compared with this directory (0 NEW, 0 CHANGED) before it was deleted from the main repo on 2026-12-24. Tips:

- `fanout/w1-avm1-amf0` `0ecf862627e2024014eea79b5b524d9342ad7191`
- `fanout/w1-avm1-lazy-proto` `e048e3a435ff0a93f77ea72d83d1c4cbd35e8031`
- `fanout/w1-avm2-classes` `e098cf48ef385113d4cb0cd9afe5f9460916a544`
- `fanout/w1-avm2-lifecycle` `9a505418eb9ce349b9626df4b46a422a4564953b`
- `fanout/w1-avm2-transform` `c734b108b47a7c6b7b9a078b4eddfeb82b5ce481`
- `fanout/w1-bitmap-filters` `6208b2c4019fcf34cb4e1bea3542446824794dfd`
- `fanout/w1-exec-order` `ccf3ede1172ced505e59e9fefb1d291f52d453b5`
- `fanout/w1-fonts-embed` `8e34c03c02fee78d67d719fe56efe752b88a58d0`
- `fanout/w1-lowq-pixels` `bb9844b5339f95afb10a1a8e8094c09a629ace80`
- `fanout/w1-net-fileref` `0bf5a924a9b6d4fcb06d3d148d4e227df2c80fda`
- `fanout/w1-rm-avm1-gnash` `99deb8b155c55e8d9c51780600f3e8ad1f14c0bf`
- `fanout/w1-shared-objects` `7ec3b25a7cd30f0914b91659d103c67b2517e763`
- `fanout/w1-version-gating` `cd7cd8daddab769db75595fd023b1bd9e13e8c09`
- `fanout/w2-avm1-rows` `8ef577dd8de867c736deb3ad3fe851f36f30830c`
- `fanout/w2-avm1-text` `aa162a91c5b015f0a6d8c7ebf3979355dbd371ca`
- `fanout/w2-avm2-core` `b6a85c7955ff41ae7b0133282fb933728496f989`
- `fanout/w2-avm2-display` `702f50684b52ee1611fe1ec808b5a4c26f9ef22e`
- `fanout/w2-avm2-text` `d47b7ba8432bce54029c57cd07640096ae6edcaa`
- `fanout/w2-high-sample-bias` `fcce0d8a36b3152f4ddd14dac844b35f93c5e4ec`
- `fanout/w2-init-action-order` `40281ea777fb13be461fd7c2e731394fb0f5d03f`
- `fanout/w2-version-gating-land` `d996a1c65cd7ade79628ec9384b25af69c1f48e6`
- `fanout/w3-avm2-display-followups` `e4c0c54bb8a42116afdfc59c6f8ad5b35e2ccf72`
- `fanout/w3-high-residues` `e9f52c18f469e929b033216ef51132f11116fd7b`
- `fanout/w3-low-residues` `7805c80b0c3dc480cc0479bbea726584ea093687`
- `fanout/w3-oracle-followups` `7a500aa1ea03d22c96e8fcb07b6b8f2b8e13e3a3`
