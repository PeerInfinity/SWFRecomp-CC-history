package {
  import flash.display.*;
  // Curves that start (rows 0-19) or end (rows 20-39) flat, at LOW. Cell (col, row) is 60 x 16 px. h = 3 + col % 10; col < 10 runs right, col >= 10 left.
  // rows 0-9: p0 = (x, y), control = p0 + (+-k, 0), p1 = p0 + (+-(k + 6), h), k = 4 (row + 1). rows 10-19: the same with p1 = p0 + (+-(k + 1), h).
  // rows 20-39: the same curves mirrored in y (flat end at the bottom). The fill is closed by the vertical x = 60 col + 2.
  // x = 60 col + 8 going right, 60 col + 56 going left.
  [SWF(width="1200", height="640", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var g:Graphics = graphics;
      for (var row:int = 0; row < 40; row++) for (var col:int = 0; col < 20; col++) {
        var h:int = 3 + col % 10, k:int = 4 * (row % 10 + 1), s:int = col < 10 ? 1 : -1, t:int = int(row / 10) % 2 ? 1 : 6;
        var x:int = col * 60 + (s > 0 ? 8 : 56), l:int = col * 60 + 2, y0:int = row * 16 + 2, y1:int = y0 + h;
        if (row >= 20) { var m:int = y0; y0 = y1; y1 = m; }
        g.beginFill(0); g.moveTo(l, y0); g.lineTo(x, y0); g.curveTo(x + s * k, y0, x + s * (k + t), y1); g.lineTo(l, y1); g.lineTo(l, y0); g.endFill();
      }
      trace("ok");
    }
  }
}
