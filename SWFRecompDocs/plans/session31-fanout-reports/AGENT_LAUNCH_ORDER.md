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
| 1 | w1-avm1-amf0 | IMPL | session_018CoDi6xfHDFj3HizS3hTDd |
| 2 | w1-shared-objects | IMPL | session_018CoDi478vKFGrEZ7pwWzAR |
| 3 | w1-avm1-lazy-proto | IMPL | session_018CoDi7JyQBNfTZguUV5JVc |
| 4 | w1-net-fileref | IMPL | session_018CoDi7VmndfktnTgSV4ZNQ |
| 5 | w1-bitmap-filters | IMPL | session_018CoDi864JZ4KXUMhTMUyVB |
| 6 | w1-avm2-transform | IMPL | session_018CoDi5dCxWvzDETAEYj2q1 |
| 7 | w1-avm2-classes | IMPL | session_018CoDi3p7EeySRHpYJWDDn1 |
| 8 | w1-avm2-lifecycle | IMPL | session_018CoDi3V1Y1FHrZcv8Citdd |
| 9 | w1-fonts-embed | IMPL | session_018CoDi6K7oEZE6tLo8gVqKZ |
| 10 | w1-rm-avm1-gnash | diagnosis | session_018CoDi6THSLq4Phic9HdpeG |
| 11 | w1-version-gating | diagnosis | session_018CoDi49wrH84YXaez1vq3N |
| 12 | w1-exec-order | diagnosis | session_018CoDi3P2sRQPoPgAgbCdS5 |
| 13 | w1-lowq-pixels | diagnosis | session_018CoDi6iD7Nor1Zjrq8YXBL |

## Local one-task sessions

- Browser ladder #1 `browser-replace-setname`: launched 2026-12-23 (brief `browser-replace-setname-prompt.md`), cwd verified.

## Grading runs

| run | code | trace | pixels | no-graphics |
|---|---|---|---|---|
| `51429328803` BASELINE (G full images) | `48f6ca597` | results `3bd8d56c4`: 5,200 rows, 4,802 pass + 210 rm + 188 failing. No code change since the last run, so every move is drift: `avm2/allow_networking` (+`__internal`), `get_qualified_class_name`, `get_qualified_super_class_name` pass → mm; `global_instance_decls`, `matrix_accuracy_test1__fp9` mm → rm. 117 rows new to master (34 pass, 9 rm, 74 mm) | 578 pass / 150 fail over all comparisons (566 / 135 on the previous run's set); drift: acid-child ×2, acid-clip-3 ×2 → pass, `acid-image`, `cache_as_bitmap/avm2_button` → fail (goldens now FP32 HIGH); 28 new comparisons incl. the `swf` suite (15 fail, 8 of them AIR variants we cannot run yet) | canary `50600014282`; mode diffs `audio/aac`, `avm2/audio_computespectrum` only |
