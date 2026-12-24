package {
  import flash.display.*;
  // Isolated quadratics at LOW. Cell (col, row) is 80 x 66 px. The curve runs from p0 = (cx + 40, cy + 2) to p1 = (p0.x + 6, p0.y + h) with
  // control c = (p0 + p1 - A) / 2, all in whole or half px; the fill is closed by a vertical line at x = cx + 2.
  // Row = height index (6) + 6 * sign pair (2: Ax > 0, Ax < 0); column = (|Ax|, Ay) pair.
  [SWF(width="960", height="792", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var H:Array = [4, 9, 16, 25, 36, 60];
      var P:Array = [[2, 0], [4, 2], [6, -4], [10, 0], [14, 8], [20, 0], [20, -16], [28, 10], [36, 0], [36, 24], [8, 30], [0, 24]];
      var g:Graphics = graphics;
      for (var s:int = 0; s < 2; s++) for (var r:int = 0; r < 6; r++) for (var c:int = 0; c < 12; c++) {
        var x:Number = c * 80 + 40, y:Number = (s * 6 + r) * 66 + 2, h:Number = H[r], ax:Number = P[c][0] * (s ? -1 : 1), ay:Number = P[c][1];
        if (Math.abs(ay) > h) ay = ay > 0 ? h : -h;
        g.beginFill(0); g.moveTo(c * 80 + 2, y); g.lineTo(x, y); g.curveTo((2 * x + 6 - ax) / 2, (2 * y + h - ay) / 2, x + 6, y + h); g.lineTo(c * 80 + 2, y + h); g.lineTo(c * 80 + 2, y); g.endFill();
      }
      trace("ok");
    }
  }
}
