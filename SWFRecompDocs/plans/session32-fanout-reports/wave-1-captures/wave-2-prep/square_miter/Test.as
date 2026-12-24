package {
  import flash.display.*;
  // Square caps and mitre joins on slanted legs at LOW. Cell (col, row) is 80 x 80 px. Direction of the first leg = 7.5 degrees * (16 (row % 3) + col).
  // Rows 0-8: one 28-px leg from the centre, square caps at both ends, width 6, 8, 12 for rows 0-2, 3-5, 6-8.
  // Rows 9-17: two 20-px legs with a 60-degree turn at the centre, mitre join (limit 10), square caps, the same three widths.
  [SWF(width="1280", height="1440", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var W:Array = [6, 8, 12], g:Graphics = graphics;
      for (var row:int = 0; row < 18; row++) for (var col:int = 0; col < 16; col++) {
        var x:int = col * 80 + 40, y:int = row * 80 + 40, a:Number = ((row % 3) * 16 + col) * 7.5 * Math.PI / 180, b:Number = a + Math.PI / 3;
        g.lineStyle(W[int(row / 3) % 3], 0, 1, false, "normal", "square", "miter", 10);
        if (row < 9) { g.moveTo(x, y); g.lineTo(x + Math.round(28 * Math.cos(a)), y + Math.round(28 * Math.sin(a))); }
        else {
          g.moveTo(x - Math.round(20 * Math.cos(a)), y - Math.round(20 * Math.sin(a))); g.lineTo(x, y);
          g.lineTo(x + Math.round(20 * Math.cos(b)), y + Math.round(20 * Math.sin(b)));
        }
      }
      trace("ok");
    }
  }
}
