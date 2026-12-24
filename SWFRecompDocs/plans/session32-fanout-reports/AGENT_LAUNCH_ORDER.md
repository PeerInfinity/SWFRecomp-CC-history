# Session 32: worker launch order / id map

Cloud-first: every slot is a cloud session in env "SWFRecomp fan-out", Opus, delivering on `fanout/<slug>`. Coordinator `s32-coordinator` is local (merge, CI dispatch, results accounting, Flash oracle). Brief: `s32-coordinator-prompt.md`.

## Before wave 1 (2026-12-24)

- Baseline: graphics `51635935908` (results `40a32b3cb`), images `51580925053` (results `a8e8fc22b`), no-graphics `51580929727`. No new run.
- FP32 captures: `pre-launch-oracles/README.md`. `tools/flash-oracle/direct_shot.py` never passed the quality setting: fixed in `da00181c6`.

## Wave 1 (cloud)

| # | slug | kind | session id / outcome |
|---|---|---|---|
