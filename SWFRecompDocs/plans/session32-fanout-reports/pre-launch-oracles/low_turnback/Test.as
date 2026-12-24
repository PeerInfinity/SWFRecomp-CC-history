package {
  import flash.display.*;
  // Quadratics that turn back in y, at LOW. Cell (col, row) is 56 x 50 px; p0 = (56 col + 16, 50 row + 4).
  // p1 = p0 + (+-dx, e), dx = 6 or 20, e = 0, 3, 8; the control point is D px below p0, D = 6, 8, 11, 14, 17, 21, 26, 33, 40,
  // at x = the chord's middle (k = 0) or 9 px further along (k = 1). The fill is the curve closed by its chord.
  // col = D index (9) + 9 k; row = e index (3) + 3 * (dx index) + 6 * (direction: 0 right, 1 left; left starts at 56 col + 40).
  [SWF(width="1008", height="600", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var D:Array = [6, 8, 11, 14, 17, 21, 26, 33, 40], E:Array = [0, 3, 8], X:Array = [6, 20], g:Graphics = graphics;
      for (var row:int = 0; row < 12; row++) for (var col:int = 0; col < 18; col++) {
        var s:int = row < 6 ? 1 : -1, x:int = col * 56 + (s > 0 ? 16 : 40), y:int = row * 50 + 4, dx:int = X[int(row / 3) % 2], e:int = E[row % 3];
        g.beginFill(0); g.moveTo(x, y); g.curveTo(x + s * (dx / 2 + (col < 9 ? 0 : 9)), y + D[col % 9], x + s * dx, y + e); g.lineTo(x, y); g.endFill();
      }
      trace("ok");
    }
  }
}
