package {
  import flash.display.*;
  // Round joins and caps at LOW. Cell (col, row) is 80 x 80 px, corner at its centre. Row = width 4 to 12; column = turn (30, 45, 60, 90, 120, 135) in two quadrants.
  // The first leg is horizontal, 28 px; the second is 28 px long, its end rounded to whole px.
  [SWF(width="960", height="720", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var T:Array = [30, 45, 60, 90, 120, 135]; var g:Graphics = graphics;
      for (var w:int = 4; w <= 12; w++) for (var c:int = 0; c < 12; c++) {
        var x:int = c * 80 + 40, y:int = (w - 4) * 80 + 40, a:Number = T[c % 6] * Math.PI / 180, q:int = c < 6 ? 1 : -1;
        g.lineStyle(w, 0, 1, false, "normal", "round", "round"); g.moveTo(x - q * 28, y); g.lineTo(x, y); g.lineTo(x + q * Math.round(28 * Math.cos(a)), y + q * Math.round(28 * Math.sin(a)));
      }
      trace("ok");
    }
  }
}
