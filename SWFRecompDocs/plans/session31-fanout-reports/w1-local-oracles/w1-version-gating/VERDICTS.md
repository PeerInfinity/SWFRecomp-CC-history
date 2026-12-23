# FP32 answers to w1-version-gating's oracle requests (coordinator, 2026-12-23)

FP32 Linux, direct mode, all 16 probes ran to their `done` line. `pin` = default pinned capture, `nopin` = unpinned cross-check
(6 probes, byte-identical to `pin`). One capture each otherwise.

| question | FP32 |
|---|---|
| instance accessors on `_root` below SWF8 | `blendMode`, `cacheAsBitmap`, `filters` read **undefined** at v5, v6 and v7. The instance HOLD is a GO |
| minimum of the "above 8" group | **9**: `Sound.prototype.areSoundsInaccessible`, `Stage.{fullScreenWidth,fullScreenHeight,fullScreenSourceRect}`. **10**: `Microphone.prototype.{setCodec,setEncodeQuality,setFramesPerPacket}`, `NetStream.prototype.getInfo`, `Stage.wmodeGPU`. These 9 are the only members that change over v8 to v10; the other 3 of the 12 (`LocalConnection.prototype.isPerUser`, `NetStream.prototype.{backBufferTime,maxPauseBufferTime}`) still read undefined at v10, so they are not gates below 11 |
| prototype at v6, v7, v8 | 1,785 members, 2 differ at each version: `MovieClip.prototype.useHandCursor` (Flash boolean, ours undefined), `XMLNode.prototype.nodeValue` (Flash undefined, ours null) |
| SWF5 states | 165 members live in ours are undefined or different in FP32 (Camera/LoadVars/LocalConnection/AsBroadcaster prototypes and others). v5 to v6 changes 1,243 members |
| write through an instance to a hidden prototype member | the prototype slot reads **string** after the write; ours stays undefined (all versions 5 to 7) |
| `mc.opaqueBackground = "W"` below SWF8 | reads back `W`: a plain property. Ours runs the setter |
| `"" + new MovieClipLoader()` (also PrintJob, ContextMenu, ContextMenuItem) at SWF5/6 | **empty string**; ours gives `[object Object]` |
| `TextField.prototype.sharpness` at v6/v7 | own (reads undefined); ours is not own |
| MovieClipLoader instance `_listeners` at SWF5/6 | object |
| "chain bit" block (lead 3), partial-clear blocks | see `observers.v{5,6,7}`: ours differs on `clear 0x400/0x1000/0x2000/0x4000` lines |
| other-version child movies | the child's secondary `_global` in ours lacks about 330 members that FP32 shows (lead 2 confirmed; a large, separate item) |

Compare per member, not per line: `presence` lines start with the SWF version.
