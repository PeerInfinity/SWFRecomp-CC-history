package {
  import flash.display.*;
  // Turned AVM2 Bitmaps: the 64 x 64 bitmap of regression/avm1_attach_bitmap_high. Cell 110 x 110 px, the Bitmap's centre near the cell's centre.
  // col = rotation 5, 15, 60, 120, 240, 300; row = scale 1 smoothed, 1 plain, .4 smoothed, .4 plain, 1.3 smoothed... (S, M below).
  // The origin is (x, y) rounded to a whole px except in the last two rows, which add (.4, .45) px.
  [SWF(width="660", height="880", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var R:Array = [5, 15, 60, 120, 240, 300], S:Array = [1, 1, .4, .4, 1.15, 1.15, 1, .4], M:Array = [true, false, true, false, true, false, false, false];
      var b:BitmapData = new BitmapData(64, 64, false, 0);
      for (var y:int = 0; y < 64; y++) for (var x:int = 0; x < 64; x++)
        b.setPixel(x, y, ((x * 37 + y * 11) & 255) << 16 | (((x * 5) ^ (y * 91)) & 255) << 8 | ((x * y * 7) & 255));
      for (var r:int = 0; r < 8; r++) for (var c:int = 0; c < 6; c++) {
        var o:Bitmap = new Bitmap(b, "auto", M[r]), a:Number = R[c] * Math.PI / 180, h:Number = 32 * S[r];
        o.scaleX = o.scaleY = S[r]; o.rotation = R[c];
        o.x = Math.round(c * 110 + 55 - h * Math.cos(a) + h * Math.sin(a)) + (r > 5 ? .4 : 0);
        o.y = Math.round(r * 110 + 55 - h * Math.sin(a) - h * Math.cos(a)) + (r > 5 ? .45 : 0);
        addChild(o); trace(r, c, o.x, o.y);
      }
      trace("ok");
    }
  }
}
