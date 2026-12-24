package {
  import flash.display.*;
  // Thick curved strokes at LOW, no caps. Rows 0-19: one curveTo per 80 x 70 px cell, width [4, 5, 6, 8, 12][row / 4], height [8, 16, 27, 40][row % 4], p0 = (80 col + 30, 70 row + 14),
  // p1 = p0 + (10, h), control point = middle + (bend, 0), bend = B[col]. Row 20 (y 1400, 100 px high): ellipses of radius 5 x 10, 10 x 5, 10 x 10, 20 x 12, 100 px apart, widths 4 then 6.
  [SWF(width="960", height="1500", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var W:Array = [4, 5, 6, 8, 12], H:Array = [8, 16, 27, 40], B:Array = [2, 5, 9, 14, 20, 28, -2, -5, -9, -14, -20, -28], R:Array = [[5, 10], [10, 5], [10, 10], [20, 12]], g:Graphics = graphics, i:int;
      for (var row:int = 0; row < 20; row++) for (var c:int = 0; c < 12; c++) {
        var x:int = c * 80 + 30, y:int = row * 70 + 14, h:int = H[row % 4];
        g.lineStyle(W[int(row / 4)], 0, 1, false, "normal", "none", "round");
        g.moveTo(x, y); g.curveTo(x + 5 + B[c], y + h / 2, x + 10, y + h);
      }
      for (i = 0; i < 8; i++) { g.lineStyle(i < 4 ? 4 : 6, 0, 1, false, "normal", "none", "round"); g.drawEllipse(i * 100 + 50 - R[i % 4][0], 1450 - R[i % 4][1], 2 * R[i % 4][0], 2 * R[i % 4][1]); }
      trace("ok");
    }
  }
}
