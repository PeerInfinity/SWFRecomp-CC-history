# Repo cleanup S4: fresh-clone checks of GETTING_STARTED.md (2026-11-28)

Three Claude Code cloud sessions followed SWFRecomp-CC's `GETTING_STARTED.md` word for word from a fresh
`git clone --depth 1` and reported every step. Copied here from the delivery branches `fanout/s4-check-*` of the main
repo.

| Report | Where | Guide at | Result |
|---|---|---|---|
| `1-cloud-default-nographics.md` | cloud default env (session_018CoDi3TqLnVixMvHy4vGuF) | `beb2daeee` | AVM1 `add` + AVM2 `hello_world` PASS (no-graphics) |
| `2-cloud-dawn-graphics.md` | cloud env with Dawn preinstalled (session_018CoDi6uNaspruPSt4SUSiF) | `beb2daeee` | both PASS, no-graphics and graphics; found the missing `zlib1g-dev` |
| `3-bare-ubuntu-docker.md` | pristine `ubuntu:24.04` Docker image in a cloud session (session_018CoDi6ryUHMjHL2SEUoTxh) | `d62ed2bd0` | both PASS in both modes, Dawn downloaded per the guide, no workaround |

Closeout: SWFRecomp-CC `SWFRecompDocs/plans/repo-cleanup-plan.md` §11.
