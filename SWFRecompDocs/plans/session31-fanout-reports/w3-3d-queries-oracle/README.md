# LOCAL ORACLE REQUESTS (w3-3d-queries)

Flash Player 32, LNX, quality high, one frame. Sources only; both compile with `asc.jar` (`-swf Test,<width>,<height>,24`) and run on our build.

| Probe | Save | What it settles |
|---|---|---|
| `turned_container` (400x400) | trace | `hitTestPoint` and `hitTestObject` of a turned Sprite with a flat child, `getObjectsUnderPoint`, the own size of a turned object in a scaled parent, an object behind the eye and one seen edge on |
| `cubic_split` (800x600) | picture | How many quadratics Flash makes of a cubic: one shape at four sizes, an S, a loop, a flat one |
