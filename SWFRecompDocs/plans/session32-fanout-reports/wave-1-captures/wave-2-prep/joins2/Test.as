package {
  import flash.display.*;
  // Round joins at LOW, turns between 45 and 90 degrees. Cell (col, row) is 100 x 100 px, corner at its centre. Row = width 6 to 24 in steps of 2.
  // Columns 0-5: first leg horizontal, turn 50, 55, 60, 65, 70, 80 degrees; column 6: 90 degrees between two 45-degree legs. Columns 7-13: the same, point-mirrored.
  // Legs are 36 px long, their ends rounded to whole px. No caps.
  [SWF(width="1400", height="1000", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var T:Array = [50, 55, 60, 65, 70, 80, 90], g:Graphics = graphics;
      for (var r:int = 0; r < 10; r++) for (var c:int = 0; c < 14; c++) {
        var x:int = c * 100 + 50, y:int = r * 100 + 50, k:int = c % 7, q:int = c < 7 ? 1 : -1;
        var a:Number = (k == 6 ? 45 : 0) * Math.PI / 180, b:Number = a + T[k] * Math.PI / 180;
        g.lineStyle(6 + 2 * r, 0, 1, false, "normal", "none", "round");
        g.moveTo(x - q * Math.round(36 * Math.cos(a)), y - q * Math.round(36 * Math.sin(a))); g.lineTo(x, y);
        g.lineTo(x + q * Math.round(36 * Math.cos(b)), y + q * Math.round(36 * Math.sin(b)));
      }
      trace("ok");
    }
  }
}
