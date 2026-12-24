package {
  import flash.display.*;
  // Thin curved strokes that nearly turn a corner, LOW, no caps. Cell 40 x 24 px. Column = bend 1-6 px right, then 1-6 left, then the same twelve with p1 4 px to the right of p0; row = height 3 to 12, for widths 1, 2, 3 in turn.
  [SWF(width="960", height="720", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var g:Graphics = graphics;
      for (var row:int = 0; row < 30; row++) for (var c:int = 0; c < 24; c++) {
        var x:int = c * 40 + 18, y:int = row * 24 + 5, h:int = 3 + row % 10, b:int = (c % 6 + 1) * (int(c / 6) % 2 ? -1 : 1), dx:int = c < 12 ? 0 : 4;
        g.lineStyle(1 + int(row / 10), 0, 1, false, "normal", "none", "round");
        g.moveTo(x, y); g.curveTo(x + dx / 2 + b, y + h / 2, x + dx, y + h);
      }
      trace("ok");
    }
  }
}
