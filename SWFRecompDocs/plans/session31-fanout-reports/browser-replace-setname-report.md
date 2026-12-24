# browser-replace-setname: REPLACE preservation and instance rename in the browser (s31, browser ladder #1)

Brief: `browser-replace-setname-prompt.md`. Predecessor: `browser-pending-finalize-report.md` (s30).

| Commit | Where | What |
|---|---|---|
| `9c67478dc` | master | Browser port of the REPLACE blocks and the name block; fixture `avm1_replace_sprite_keeps_clip`. Browser only |
| `a9b5c1748` | master | Browser gets the Remove + Place vacate that `99162544a` added to the CI builds only. Browser only |
| `878a06fc1` | LOCAL branch `local/s31-root-remove-place-emission`, not pushed | Recompiler emits both tags of a root Remove + Place; the new clip's script binds to the new clip; two fixtures. **CI code: needs grading** |

## 1. Verdicts

| Item | Verdict |
|---|---|
| 1. Cross-frame sprite REPLACE (`tagPlaceObject2`, `tagPlaceObject2Ratio`) | **Ported.** The browser differed from native and now matches FP32 |
| 2. `tagSetInstanceName` with a pending finalize | **Ported, but native was wrong too.** FP32 makes a fresh clip with the new name; CI kept the dying clip's name. The exec-order landing (`99162544a`) fixed most of it while this session ran; the rest is the branch |

## 2. Mechanism

Line numbers are `SWFModernRuntime/src/libswf/tag.c` at `a9b5c1748`.

- **REPLACE**: a REPLACE naming another sprite keeps the clip (name, variables, playhead, scripts); only matrix, colour transform and ratio
  apply. The blocks that do this (`:14503`, and the twin in `tagPlaceObject2Ratio` `:14958`) were CI-only, so the browser built the new sprite.
- **Name**: `tagSetInstanceName` (`:17663`) renamed the occupant in place in the browser, whatever the coming Place did with it. It now
  holds the name until the placement, as in CI.
- **Collapsed tags**: `tagReplaceObject2RatioWithClipActions` (`:15545`, browser arm) sets `char_id = 0` first; otherwise the newly
  ungated REPLACE block would keep the clip it has just invalidated.
- **Vacate**: `ng_vacate_pending_removal` (`:15996`) parks a dying entry when a same-frame Place takes its depth. Its two calls
  (`:13953`, `:14925`) sat inside CI gates. They now run in every build and replace the browser-only guard of `9c67478dc`.

Functions touched on master: `tagPlaceObject2`, `tagPlaceObject2Ratio`, `tagSetInstanceName`, `tagReplaceObject2RatioWithClipActions`.
On the branch: `ng_mc_for_sprite_obj` (`tag.c`) and the `SWF_TAG_REMOVE_OBJECT_2` case of the root timeline (`SWFRecomp/src/swf.cpp`).

## 3. The branch (to land and grade)

1. **Recompiler.** For a root Remove + Place at one depth, when the old clip had clip actions, it folded the two tags into one
   `tagReplaceObject2RatioWithClipActions` call; when the new clip had none it dropped the Remove, and the old clip survived. Flash
   makes a new clip in both cases. It now always emits `tagRemoveObject2`. The folding code (`buffered_removes`, `depth_clip_actions`,
   the `tagReplaceObject2RatioWithClipActions` emission) can no longer be reached and can be deleted.
2. **Script binding.** With the same name re-used, `ng_mc_for_sprite_obj` returned the dying clip, so the new clip's frame-1 script
   ran on it (`B f1 s v=8`; FP32 `v=undefined`). It now prefers a live clip of that name. This is a defect left by `99162544a`.

An earlier version of this branch carried its own vacate. It was dropped in favour of the landed one.

**Price**

| Check | Result |
|---|---|
| Generated C, both recompilers, all 5,638 SWFs on disk under `ruffle-tests/tests/swfs` plus the fixtures | 40 differ: `avm1/unload`, the new fixture, and 38 copies in the untracked Doodle Jump randomizer harness (`_swfbridge/livetest`) |
| `avm1/unload` | passes before and after, both modes |
| 30 rows with a same-frame Remove + Place at one depth, before vs after, both modes | no status or line-count change |
| Both branch fixtures | fail on `dd7864f53` (`a9b5c1748` before its last rebase; no-graphics), pass after in both modes |

The 30-row run was made on base `0d4c9e000`. The generated-C comparison, `avm1/unload` and the fixtures were re-run on `d9e2d5856`. The
runtime half (`ng_mc_for_sprite_obj`) was priced only on those rows, so the grading run is its real price.
Doodle Jump's own generated C changes with the branch; the branch build of the game was **not** smoked.

## 4. Browser before and after

`child_probe`, first line that differs from the FP32 golden (`=` is a full match). "Before" is `32a118a49`; the other columns are builds on `0d4c9e000`.

| Test | Before | master | branch |
|---|---|---|---|
| `avm1_replace_sprite_keeps_clip` | 15 | `=` | `=` |
| gnash `replace_sprites1test` | 6 | `=` | `=` |
| `avm1_remove_place_rename_pending_unload` | 12 | 17 (same-name script binding) | `=` |
| `avm1_remove_place_clip_actions` | 19 | 19 (collapsed tags) | `=` (55-line prefix) |
| gnash `RegisterClassTest4` | 3 | 3 | 3 |
| gnash `loop_test10` | 6 | 6 | 6 |

The last two still fail for other reasons (§6).

## 5. Native proof and smokes

`gcc -E -P` of `tag.c`, parent vs commit, identical in both define sets:

| Commit | `NO_GRAPHICS` | `USE_WEBGPU OFFSCREEN_RENDER NDEBUG` |
|---|---|---|
| `9c67478dc` | `3d9c0cd4…` | `7a5dbf74…` |
| `a9b5c1748` | `1fe55957…` | `4a4aba36…` |

- **N**: 984/984 `NF` lines identical to the stored trace, on both master commits. (One run of the second stopped at 708 identical lines: the 150 s
  limit on a loaded machine; 984 with a longer limit.)
- **Doodle Jump**: gameplay reached 3/3 on `9c67478dc`; 2/3 and then 6/6 on the second commit. The miss goes from root frame 0 to 2 instead of 1.
  The build from before this session does it too (1/3 and 1/6), so it is not new. The cause was not looked into.
  `dj_alive.py` was not in the repo, so an equivalent script was written for this session.
- The second commit's smokes ran on base `0d4c9e000`; after the final rebase only the md5 proof was repeated.

## 6. Next

1. **Next slice (S/M): browser `loop_test10` and `RegisterClassTest4`.** `loop_test10` line 6: a backward goto prints "Failed to place object at
   depth 100" and re-creates only `mc3`. `RegisterClassTest4` line 3: `load` runs before the constructor's `2 0`. The `99162544a` onLoad slot
   and the goto load slot (`queue_placed_mc_onload`, `load_deferred`) are gated CI-only: start there.
2. Every build: after its unload has drained, a dying clip still resolves in Flash for the rest of that frame through member lookup
   (`_root.a` is a movieclip, `getDepth` -16386). Ours gave undefined at `32a118a49`; not re-checked after `99162544a`.
3. Delete the unreachable folding code once the branch has landed.
