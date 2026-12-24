# LOCAL ORACLE REQUESTS (w3-avm2-3d-strokes)

Flash Player 32, LNX, quality high, one frame. Sources only (`*.swf` is git-ignored here). Each one compiled
for us with the `asc.jar` of the Ruffle checkout, so any AS3 compiler should do:

```
java -cp $RUFFLE/tools/asc/asc.jar macromedia.asc.embedding.ScriptCompiler -AS3 -strict \
     -import playerglobal.abc -swf Test,<width>,<height>,24 -out test Test.as
```

`playerglobal.abc` is the import library that Ruffle's build leaves as `playerglobal_import.abc`.

| Probe | Save | What it settles |
|---|---|---|
| `turned_paint` (400x400) | picture | How a turned object is drawn: our `ours.png` follows the perspective that `width` and `height` obey. Also a turned child in a turned parent, a non-uniformly scaled parent, a stroke, a bitmap, a back face |
| `turned_query` (200x200) | trace | `getBounds`, `getRect`, `pixelBounds`, `localToGlobal`, `globalToLocal`, `hitTestPoint` and the parent's size for a turned object; `pixelDissolve` on 11 areas from 15 to 3,072 pixels |
| `curve_split` (800x600) | picture | From which turn Flash cuts a quadratic in two before it offsets it (between 90 and 143 degrees), curves with unequal arms in both directions, and a cubic |
| `hole_ties` (400x400) | trace | Which side the tips of a hole belong to, in twips |
