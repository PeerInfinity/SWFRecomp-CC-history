# Flash Player 32 answers to w3-3d-queries (Linux, HIGH, 2026-12-24)

Compiled with the Flex SDK's `mxmlc -target-player=11.1` (SWF 14).

**`turned_container.lnx.txt`** against `da3470847`: 11 of 17 lines equal, including every `hitTestPoint` grid of a turned container. Open leads:

| Lines | Flash | ours |
|---|---|---|
| `hitTestObject child`, 3 | only the first probe hits (`#............`), the same for X, Y and z: the child's box is the flat one | the box of the drawn place |
| `scale 1.3`, `scale 2.7`: size in the parent | 60.95, 115.95 | 61, 116 |
| `behind 0`: points of an object behind the eye | (565, 532), (189.2, 179.2) | (0, 0), (0, 0) |

**`cubic_split.lnx.png`**: captured, not analysed.
