**Network-policy and FileReference rows, AVM1 + AVM2 (M; IMPLEMENTATION in wave 1).**

You deliver a LANDABLE patch: follow the **Wave-2 additional rules** in `BRIEFS_COMMON.md` too; deliver `w1-net-fileref.patch`.

Rows (exact list: `wave1-new-failing.txt`):
- `avm1/allow_networking` + `__internal` + `__none` (new), and `avm1/load_vars_allow_networking`. The AVM2 twin
  `avm2/allow_networking` + `__internal` + `__none` drifted upstream (`04e69d266`: `Test.as`, SWF and goldens changed): 3 missing
  `Navigator::fetch http://example7.com/video.flv` lines, and at `none` `SecurityError #2146` from `NetConnection/connect` and
  siblings. `avm2/local_connection_allow_networking` passes; keep it. Our `allowNetworking` policy for AVM1 does not exist yet:
  it is a per-variant `player_options.allow_networking` (see how the AVM2 build receives it from `verify_output.py`).
  The first AVM1 gap is independent of policy: `LoadVars.send` returns undefined and never navigates (golden: POST, `true`).
- `avm1/file_reference_download_request`, `_download_cancel_request`, `_post_data`, `_upload_request`: downloads now really
  FETCH through the navigator (localhost mapping, progress chunks from `?debug-chunk-size=`), and `postData` has coercion rules.
  Register §1c calls `download()/upload()/postData` "NO-GO, nothing to do"; its reopen criterion ("a graded row needs it") is now met.
- NOT yours: `system_capabilities_player_type`, `shared_object*` (sibling w1-shared-objects, which also edits the subtest/variant code in
  `verify_output.py`: keep your edits there small and name the functions).
- `avm1/timer_run_actions`, `avm1/loadmovie_replace_root`, `avm1/root_onload_loaded_level`: drifted or new; confirm pass.

These tests grade HARNESS log lines (`Navigator::…`) as well as Flash behaviour. Flash cannot be captured for a remote navigator, so
the golden stands unless a trace line disagrees with FP32. Gate: every AVM1/AVM2 row whose golden contains `Navigator::`, and every
`file_reference*` / `filereference*` row; name them and state 0 losses. If `verify_output.py` must change, keep it minimal and
list each change: the coordinator grades it on CI. The browser build must still link (`#ifdef` arms).
