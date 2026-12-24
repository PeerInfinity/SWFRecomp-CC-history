package {
  import flash.display.*; import flash.geom.*;
  // Row 1: magnified runtime fills, smoothed. Row 2: the same unsmoothed. Rows 3, 4: Bitmap objects, smoothing on / off.
  public class Test extends Sprite {
    public function Test() {
      var b:BitmapData = new BitmapData(64, 64, false, 0);
      for (var y:int = 0; y < 64; y++) for (var x:int = 0; x < 64; x++)
        b.setPixel(x, y, ((x * 37 + y * 11) & 255) << 16 | ((x * 5 ^ y * 91) & 255) << 8 | ((x * y * 7) & 255));
      var mags:Array = [1.5, 3, 8, 1.25];
      for (var r:int = 0; r < 2; r++) for (var i:int = 0; i < 4; i++) {
        var s:Shape = new Shape(); s.x = 10 + i * 130; s.y = 10 + r * 110; if (i == 3) { s.x += .4; s.y += .45; }
        s.graphics.beginBitmapFill(b, new Matrix(mags[i], 0, 0, mags[i]), true, r == 0); s.graphics.drawRect(0, 0, 100, 90); s.graphics.endFill(); addChild(s);
      }
      var mins:Array = [1, .75, .5, .4, .2, .75, .4, 1.5];
      for (r = 0; r < 2; r++) for (i = 0; i < 8; i++) {
        var o:Bitmap = new Bitmap(b, "auto", r == 0); o.x = 10 + (i % 8) * 66; o.y = 235 + r * 80; if (i == 5 || i == 6) { o.x += .4; o.y += .45; }
        o.scaleX = o.scaleY = mins[i]; if (i == 7) { o.scaleX = o.scaleY = 1.1; } addChild(o);
      }
      trace("done");
    }
  }
}
