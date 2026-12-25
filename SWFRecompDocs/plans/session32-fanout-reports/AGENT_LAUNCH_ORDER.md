# Session 32: worker launch order / id map

Cloud-first: every slot is a cloud session in env "SWFRecomp fan-out", Opus, delivering on `fanout/<slug>`. Coordinator `s32-coordinator` is local (merge, CI dispatch, results accounting, Flash oracle). Brief: `s32-coordinator-prompt.md`.

## Before wave 1 (2026-12-24)

- Baseline: graphics `51635935908` (results `40a32b3cb`), images `51580925053` (results `a8e8fc22b`), no-graphics `51580929727`. No new run.
- FP32 captures: `pre-launch-oracles/README.md`. `tools/flash-oracle/direct_shot.py` never passed the quality setting: fixed in `da00181c6`.

## Wave 1 (cloud)

| # | slug | kind | session id / outcome |
|---|---|---|---|
| 1 | w1-gnash-textfield | IMPL | session_018CoDi3NnUtXMR6cQcDe2QD |
| 2 | w1-gnash-input | IMPL | session_018CoDi79RvUbCdwZ3GJtvz9 |
| 3 | w1-gnash-core | IMPL | session_018CoDi4mD8jGPGrRfAkrB7H |
| 4 | w1-platform-rows | diagnosis | session_018CoDi69KCU9o3nRxWv73St |
| 5 | w1-avm1-target-paths | IMPL | session_018CoDi4R2TUDbM2R77SwWEQ |
| 6 | w1-global-builders | diagnosis | session_018CoDi6B2PVKbZaDB2SdFVo |
| 7 | w1-avm1-captured-rules | IMPL | session_018CoDi4mz2WP5vad5WPgjEQ |
| 8 | w1-avm2-small | IMPL | session_018CoDi6igtg2YTJwgyWLJGn |
| 9 | w1-avm2-loaders | diagnosis | session_018CoDi74W1QDyTNnUnbUbs6 |
| 10 | w1-device-text | diagnosis | session_018CoDi3yrdN4y1koyEJLxnE |
| 11 | w1-3d-objects | IMPL | session_018CoDi5jT1GgDkuCAk69gWY |
| 12 | w1-lowq-curves | IMPL | session_018CoDi7AYe2J3k1Lq2RW3Ui |
| 13 | w1-lowq-caps | IMPL | session_018CoDi6zQwefLGCGS6tKgcP |
| 14 | w1-lowq-scenes | IMPL | session_018CoDi4hjXyEMVAU53w9j4s |
| 15 | w1-bitmap-edges | IMPL | session_018CoDi49NMzk2ntG9qmPBFW |

## Local one-task sessions

- Browser ladder #1 `browser-path-resolvers`: brief `browser-path-resolvers-prompt.md`; not launched yet. The quiet window ended at 12:15 PT on 2026-12-24.

## Handoff

- 2026-12-24 13:15 PT: `s32-coordinator` to `s32-coordinator-2` (second compaction). Brief: `s32-coordinator-2-prompt.md`.
- 2026-12-24 15:20 PT: `s32-coordinator-2` to `s32-coordinator-3` (second compaction). Brief: `s32-coordinator-3-prompt.md`.
- 2026-12-24 18:10 PT: `s32-coordinator-3` to `s32-coordinator-4` (second compaction). Brief: `s32-coordinator-4-prompt.md`.
- 2026-12-24 20:30 PT: `s32-coordinator-4` to `s32-coordinator-5` (second compaction). Brief: `s32-coordinator-5-prompt.md`.

## Wave 2, launched 2026-12-24 by `s32-coordinator-2` (base `f774a5165`)

| slot | cloud session |
|---|---|
| w2-filters | session_018CoDi5pPAvehrkjUnhgHfn |
| w2-gradients | session_018CoDi7ifw94u3CLwDF1MFe |
| w2-lowq-strokes | session_018CoDi7HEUjGEceRXxaCZK5 |
| w2-3d-layers | session_018CoDi881skcPNxtHFF8S3e |
| w2-embedded-text | session_018CoDi5EqJY9jwRKu89VN2F |
| w2-avm1-paths | session_018CoDi7G811NFebAafdC5Xe |
| w2-avm1-media | session_018CoDi5wFuxjeUWfVmaZDB1 |
| w2-avm2-loaders | session_018CoDi3qJfnd6W6xL8EtftQ |
| w2-avm2-rules | session_018CoDi46NHPPiYKx6gykoDH |
| w2-input-picks | session_018CoDi3wpqYR3JPQXYzFmTD |
| w2-global-instances | session_018CoDi3rsSAQvR7VPNkmD4v (base `b2dad8083`) |
| browser-path-resolvers (local, browser ladder 1) | launched on the maintainer's laptop |

## Wave 3, launched 2026-12-24 by `s32-coordinator-3` (base `2ef4a2be8`)

| slot | cloud session |
|---|---|
| w3-avm1-children | session_018CoDi3wfuCdYLfskRG7wfs |
| w3-avm1-small | session_018CoDi4ju1edAhqH83Kb7Lp |
| w3-lowq-residues | session_018CoDi6CMWKFb5Rzd3Psoqd |
| w3-pixel-tail | session_018CoDi89yCCkpKio2gxDr1S |
| w3-avm2-media | session_018CoDi6FU2wnsuKLXX2efke |
| w3-speed | session_018CoDi3PG1xrG19UKfa7v91 |

## Wave 4, launched 2026-12-24 by `s32-coordinator-4`

| slot | base | cloud session |
|---|---|---|
| w4-turned-objects | `7201a51d1` | session_018CoDi4HtaJhTuKHa2RNEqV |
| w4-filter-rows | `7201a51d1` | session_018CoDi4yc27MhCRstfVKLb3 |
| w4-high-raster | master, plus `fanout/w3-pixel-tail` | session_018CoDi5JreWtQi9KFXkPXoG |

## Branch tips at the prune (2026-12-24)

Every branch printed 0 NEW and 0 CHANGED. Two fixture sources were not landed as delivered, on purpose: `avm2_date_october_clock` (replaced by the captured `avm2_date_clock_changes`) and the generator of `avm2_weak_dictionary_keys` (its movie is compiled from ActionScript now).

| branch | tip |
|---|---|
| `fanout/w1-3d-objects` | `2fce2b589` |
| `fanout/w1-avm1-captured-rules` | `d11040736` |
| `fanout/w1-avm1-target-paths` | `7d0a1a042` |
| `fanout/w1-avm2-loaders` | `450987e53` |
| `fanout/w1-avm2-small` | `9e8778d55` |
| `fanout/w1-bitmap-edges` | `a76d2aeec` |
| `fanout/w1-device-text` | `cff014366` |
| `fanout/w1-global-builders` | `d387e5479` |
| `fanout/w1-gnash-core` | `a34bf85b1` |
| `fanout/w1-gnash-input` | `c49bc3bdb` |
| `fanout/w1-gnash-textfield` | `776128027` |
| `fanout/w1-lowq-caps` | `89d4f2275` |
| `fanout/w1-lowq-curves` | `2c6af8f0d` |
| `fanout/w1-lowq-scenes` | `b59d404de` |
| `fanout/w1-platform-rows` | `483e9d197` |
| `fanout/w2-3d-layers` | `6065d66d6` |
| `fanout/w2-avm1-media` | `26fd0872d` |
| `fanout/w2-avm1-paths` | `00b164fc2` |
| `fanout/w2-avm2-loaders` | `c86f9401b` |
| `fanout/w2-avm2-rules` | `5385cd3eb` |
| `fanout/w2-embedded-text` | `1266a5abc` |
| `fanout/w2-filters` | `84357499c` |
| `fanout/w2-global-instances` | `81b9afd02` |
| `fanout/w2-gradients` | `68da04bb2` |
| `fanout/w2-input-picks` | `46ff8bf1b` |
| `fanout/w2-lowq-strokes` | `d514e4048` |
| `fanout/w3-avm1-children` | `b1edcbca1` |
| `fanout/w3-avm1-small` | `d12259f2a` |
| `fanout/w3-avm2-media` | `2ede798fb` |
| `fanout/w3-lowq-residues` | `bbe20fe9f` |
| `fanout/w3-pixel-tail` | `c208c49f8` |
| `fanout/w3-speed` | `18d20d326` |
| `fanout/w4-filter-rows` | `5c128ee19` |
| `fanout/w4-high-raster` | `6841c4210` |
| `fanout/w4-turned-objects` | `35080134d` |
