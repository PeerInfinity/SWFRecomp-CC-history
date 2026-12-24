package {
  import flash.display.*;
  // Cubic fills at LOW: 120 single cubics, one per 80 x 90 px cell, closed by the straight line back to the start. p0 = (80 col + 30, 90 row + 12), p3 = p0 + (12, h), h = [8, 14, 22, 33, 45, 60][row % 6].
  // Rows 0-5 monotone in y, rows 6-11 S-shaped for even columns and turning back in y for odd ones. Offsets of the two control points: D[col], scaled by h.
  [SWF(width="800", height="1080", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var H:Array = [8, 14, 22, 33, 45, 60], X:Array = [4, 8, 13, 19, 26, -4, -8, -13, -19, -24], g:Graphics = graphics;
      for (var row:int = 0; row < 12; row++) for (var c:int = 0; c < 10; c++) {
        var x:int = c * 80 + 30, y:int = row * 90 + 12, h:int = H[row % 6], d:int = X[c], back:Boolean = row > 5 && c % 2 == 1, s:int = row > 5 && c % 2 == 0 ? -1 : 1;
        g.beginFill(0); g.moveTo(x, y);
        g.cubicCurveTo(x + d, back ? y + h : y + Math.round(h / 3), x + 12 + s * d, back ? y : y + Math.round(2 * h / 3), x + 12, y + h);
        g.endFill();
      }
      trace("ok");
    }
  }
}
