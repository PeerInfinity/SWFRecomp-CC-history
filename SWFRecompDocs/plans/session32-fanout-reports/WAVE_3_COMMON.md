# Wave 3 of session 32: what changed since `BRIEFS_COMMON.md` (read that first)

- **Base:** `origin/master` as you fetch it (`2ef4a2be8` or later). Ruffle mirror `8ac301c9348f`; 149 `flash_fixes` entries.
- **Numbers:** `INTERIM_1_LEDGER.md`, section "Interim 4". Interim 3 (`ac363c83e`) had 5,173 of 5,345 trace rows and 649 of 755 pictures; the patches of interim 4 are on master and being graded while you start.
- **New Flash captures:** `wave-1-captures/README.md`, last section, and `wave-1-captures/after-interim-3/`.
- **The Flash oracle can replay a mouse now** (Linux): `run_trace.py --mouse` plays the clicks and moves of an `input.json` beside the SWF, with a fixed delay for each step. Give the log line after which it should start.
  LocalConnection captures run in a private IPC namespace.
- **`w2-filters` has not been merged yet.** It edits the filter passes of `render_webgpu.c` and `fb_*` in `avm2_bitmap.c`. Do not work there.
- **Check your report's numbers on the tree you deliver.** One wave-2 report quoted a picture result from before its last merge; the merge had undone it, and the row failed here. After your last merge, run every headline row again, and only then write its number.
- **`--recompile`** after every recompiler change or merge, and rebuild `SWFRecomp/build` first.
- **Hand in early if you run long:** push a complete state with "Status: interim" at the top, then go on. Do not wait for a render canary to deliver; CI grades every picture.
- A golden that is not Flash's is never chased. Name it as a `flash_fixes` candidate with the capture, or ask for the capture. Only the maintainer decides between two valid recordings.
