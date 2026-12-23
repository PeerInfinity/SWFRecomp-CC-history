**AVM1 lazy native prototypes, XML.loaded, and the other new AVM1 object-model rows (M; IMPLEMENTATION in wave 1).**

You deliver a LANDABLE patch: follow the **Wave-2 additional rules** in `BRIEFS_COMMON.md` too; deliver `w1-avm1-lazy-proto.patch`.

New failing upstream rows, all `avm1/` (exact list: `wave1-new-failing.txt`):
- **Lazy prototype members** — `button_prototype_lazy`, `lazy_prototype_primitive`, `netstream_prototype_lazy` (rm),
  `print_job_prototype_lazy`, `text_field_prototype_lazy`, `xml_prototype_lazy`; passing siblings to keep:
  `lazy_prototype_shared`, `text_format_prototype_lazy`, `video_prototype_lazy*`. Flash adds a native class's accessor
  members (`tabIndex` on Button, 30 on TextField, 5 on PrintJob, 6 on XML, `font`… on TextFormat) to **whatever object is
  the instance's prototype when the native constructor (or placement) first runs**, not to the class prototype at startup;
  `super()` in a subclass puts them on the SUBCLASS prototype; a primitive `prototype` receives nothing. We already do this for
  Video and TextFormat: find that mechanism and generalise it to a table.
- **`xml_loaded`** (28 lines): `XML.loaded`/`status` as accessors whose own/inherited storage follows the same model.
- `text_field_movie_clip_loader_own_listeners`: each TextField / MovieClipLoader gets its OWN `_listeners` array containing itself.
- `button_nested`: a nested button's `_currentframe/_totalframes/_framesloaded` are `undefined`.
- `unload_movie_removed_clip_targets`: target of a removed clip inside `tellTarget`.
- `avm1/global_proto_decls` (Ruffle `cf438d3c7` changed its `output.ruffle.txt`): it was rm and dropped to mismatch. Its golden is
  Flash. It is a real-gap row (~878 diff lines at s30): report which lines the lazy model moves; a flip is not expected.

**The prototype-member layout is generated**: `scripts/gen_avm1_native_table.py` and `setupNativeFuncOwnProps`
(s30 `w2-native-table-land-report.md`, `w2-native-instance-report.md`). You are the SOLE owner of those this wave. Guard:
every decls / `globals_swf*` / `native_objects_*` / gnash `argstest`, `ButtonEventsTest`, `TextField-v*`, `XML-v*` row, before/after, diff
CONTENT and not only status (s30's one unpredicted loss was `ButtonEventsTest`, a member-order change).
Riders (S, FP32-settled at s30, only if cheap here): `for (k in Object)` must list nothing (we list `__proto__,constructor`);
Error.prototype own slots. L-b of the native-instance report (XML.prototype is a real XML node in FP32) may fall out of `xml_loaded`.
