# Session 33: worker launch order / id map

Cloud-first: every slot is a cloud session in env "SWFRecomp fan-out", Opus, delivering on `fanout/<slug>`. Coordinator `s33-coordinator` is local (merge, CI dispatch, results accounting, Flash oracle, real-GPU timing). Brief: `s33-coordinator-prompt.md`.
Baseline: graphics and pictures `51735087421` (results `533cd79d3`), no-graphics `51735102746` (results `9b505799c`). No new run.

## Wave 1 (cloud)

| # | slug | session id / outcome |
|---|---|---|
| 1 | w1-frame-loop | session_018CoDi81FKroH2CJiGvRwSa |
| 2 | w1-high-scan-cost | session_018CoDi5FHLiM1zWm5WdVWbh |
| 3 | w1-gpu-uploads | session_018CoDi4EVgdkiaWHJs7UnGD |
| 4 | w1-avm2-ops | session_018CoDi579Sy89bCTGAUG2ka |
| 5 | w1-high-loaded-fills | session_018CoDi4rW8WXcWNmMR8Z9M2 |
| 6 | w1-high-masks | session_018CoDi6HqREPwTQugf4n8N3 |
| 7 | w1-high-curves | session_018CoDi74cCauRd7sLRQx9cF |
| 8 | w1-translucent | session_018CoDi6NSUw1sUXiwQNv3GG |
| 9 | w1-stage3d | session_018CoDi41Jgj5gXStM4n3kqt |
| 10 | w1-text-rows | session_018CoDi6uzYMnyvYFN8hZW6L |
| 11 | w1-pixel-tail | session_018CoDi7qq2ijxydavgx54JG |
| 12 | w1-trace-small | session_018CoDi6nEU1uhtH3d8WnRfk |
| 13 | w1-high-text | session_018CoDi6nGwQeQ2YfvaNYwUn |
| 14 | w1-turned-gradients | session_018CoDi7JAHKY2jLHaEnxYWm |
| 15 | w1-clip-masks | session_018CoDi3RWwChZqfSoS8qnva |

Slots 1 to 12 launched 2026-12-25 00:01 PT (base: master `2ebe3ad2e`, code `d69e2afb5`). Slots 13 to 15 (`w1-high-text`, `w1-turned-gradients`, `w1-clip-masks`) launched about 00:35 PT, after the captures (`pre-launch-oracles/`).

## Wave 2 (cloud)

| # | slug | session id / outcome |
|---|---|---|
| 1 | w2-gradient-spread | session_018CoDi7sch39odMJu2pyMDW |
| 2 | w2-arc-joins | session_018CoDi4huTCwdrVeSwSojGm |
| 3 | w2-loaded-spawn | session_018CoDi5iYS3nrj8pTj6VstA |
| 4 | w2-enterframe-goto | session_018CoDi4NWt8Z1Er57BASp9E |
| 5 | w2-definefont4 | session_018CoDi5Wb6RwqbnQc3ecm3W |
| 6 | w2-clip-tables | session_018CoDi7dzeXdmgjbsicZp5b |
| 7 | w2-stage3d-tail | session_018CoDi3QWB32jLW1V6nKtJT (03:35 PT, base `8af362056`) |

Launched 2026-12-25 02:26 PT, base master `acd6e697e`. More follow once the four open renderer slots of wave 1 have landed.

## Wave 3 (cloud)

| # | slug | session id / outcome |
|---|---|---|
| 1 | w3-morph-scan | session_018CoDi6gnXwpLoGsxsZu98o |
| 2 | w3-draw-text | session_018CoDi4gqDnyTVkJviW4o9F |
| 3 | w3-scaled-window | session_018CoDi4WydqU1AdYG3863iC |
| 4 | w3-blend-levels | session_018CoDi61vT6RdEpKsdes1qE |
| 5 | w3-xml-enumerable | session_018CoDi5YNjzZzn38ZPH1wsp |
| 6 | w3-delete-property | session_018CoDi5ExW614NdG13wSbHX |
| 7 | w3-place-memory | session_018CoDi6Xi6NfDXWmazDJgDb (06:13 PT) |
| 8 | w3-fill-paints | session_018CoDi71BpoZoe8eaRm8j9v (07:02 PT) |

Launched 2026-12-25 06:11 PT, base master `a41ad895e`.

## Wave 4 (cloud)

| # | slug | session id / outcome |
|---|---|---|
| 1 | w4-scene-subpixels | session_018CoDi5Q6fRzngkBsq6mfNB |
| 2 | w4-enlarged-bitmap | session_018CoDi7d1rd6c4btqLmiGDM |
| 3 | w4-cached-low | session_018CoDi6vFfhFQw4aqQAZ5JK |

Launched 2026-12-25 08:28 PT, base master `fb8712707`.

## Wave 5 (cloud)

| # | slug | session id / outcome |
|---|---|---|
| 1 | w5-memory-faults | session_018CoDi6KVdioEFup8BmjFCa |
| 2 | w5-clip-properties | session_018CoDi73eeskTA613vP1Ut6 |
| 3 | w5-version-edges | session_018CoDi3VeUcZ7qkJxtfC52M |
| 4 | w5-text-runtime | session_018CoDi4x3zp4BEd1U3CSvjT |

Launched 2026-12-25 10:46 PT, base master `b0b826f6c`.

## Local one-task sessions

- Browser ladder #1 `browser-loaded-clicks`: brief `browser-loaded-clicks-prompt.md`; launched 00:29 PT.

## Wave 6 (cloud)

| # | slug | session id / outcome |
|---|---|---|
| 1 | w6-edge-switch | session_018CoDi5bfhBVRQyuv6f4epi |

Maintainer's ruling behind it (⚖ the maintainer 2026-12-25, 12:00 PT, through the decisions liaison; record checked in its transcript): a Fast / Accurate switch in browser builds, accurate by default if real games (N, Snake, Doodle Jump) stay smooth, otherwise fast.

## Wave 7 (cloud)

| # | slug | session id / outcome |
|---|---|---|
| 1 | w7-field-variables | session_018CoDi5Wmm5NGkMDXFqZHcM |
| 2 | w7-align-zones | session_018CoDi6ZevV62ucqKEqd2Uf |
| 3 | w7-event-order | session_018CoDi6eSQaPQ4jWwAjkAGx |
| 4 | w7-scan-memory | session_018CoDi6yzPQsVnQ9H6Yww2z |

Launched 2026-12-25 about 13:50 PT, base master `0d31a7b94`; #4 at 14:45 PT on `e9ecbed1f`.
