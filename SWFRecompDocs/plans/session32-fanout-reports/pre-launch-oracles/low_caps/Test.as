package {
  import flash.display.*;
  // Round caps at LOW, one 28 px leg per cell of 80 x 80 px, from the cell's centre. Direction = 7.5 degrees * (16 (row % 3) + col), clockwise
  // on screen from +x; width = 6, 8, 10, 12 for rows 0-2, 3-5, 6-8, 9-11. The far end is rounded to a whole px (Math.round), so the
  // leg's real direction is that of (round(28 cos a), round(28 sin a)). Both ends have a cap.
  [SWF(width="1280", height="960", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      var g:Graphics = graphics;
      for (var row:int = 0; row < 12; row++) for (var col:int = 0; col < 16; col++) {
        var x:int = col * 80 + 40, y:int = row * 80 + 40, a:Number = ((row % 3) * 16 + col) * 7.5 * Math.PI / 180;
        g.lineStyle(6 + 2 * int(row / 3), 0, 1, false, "normal", "round", "round");
        g.moveTo(x, y); g.lineTo(x + Math.round(28 * Math.cos(a)), y + Math.round(28 * Math.sin(a)));
      }
      trace("ok");
    }
  }
}
