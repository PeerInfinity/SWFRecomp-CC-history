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
@@ROWS@@

## Grading runs

| run | code | trace | pixels | no-graphics |
|---|---|---|---|---|
| `51429328803` BASELINE (G full images) | `48f6ca597` | pending | pending | canary `50600014282` |
