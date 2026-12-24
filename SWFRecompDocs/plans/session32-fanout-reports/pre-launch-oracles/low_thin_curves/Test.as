package {
  import flash.display.*;
  // Thin curved strokes at LOW: width 1, 2, 3, caps none. Cell (col, row) is 60 x 50 px. p0 = (60 col + 28, 50 row + 4), p1 = p0 + (6, h),
  // h = 9, 16, 25, 40; second difference A = p0 - 2c + p1 from P (Ax negated in rows 12-23, |Ay| capped at h).
  // row = h index (4) + 4 * (width - 1) + 12 * (sign of Ax). The control point is on a half px where Ax or h - Ay is odd.
  [SWF(width="720", height="1200", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var H:Array = [9, 16, 25, 40], P:Array = [[2, 0], [4, 2], [6, -4], [10, 0], [14, 8], [20, 0], [20, -16], [28, 10], [36, 0], [36, 24], [8, 30], [0, 24]], g:Graphics = graphics;
      for (var row:int = 0; row < 24; row++) for (var c:int = 0; c < 12; c++) {
        var x:int = c * 60 + 28, y:int = row * 50 + 4, h:int = H[row % 4], ax:Number = P[c][0] * (row < 12 ? 1 : -1), ay:Number = P[c][1];
        if (Math.abs(ay) > h) ay = ay > 0 ? h : -h;
        g.lineStyle(1 + int(row / 4) % 3, 0, 1, false, "normal", "none", "round");
        g.moveTo(x, y); g.curveTo((2 * x + 6 - ax) / 2, (2 * y + h - ay) / 2, x + 6, y + h);
      }
      trace("ok");
    }
  }
}
