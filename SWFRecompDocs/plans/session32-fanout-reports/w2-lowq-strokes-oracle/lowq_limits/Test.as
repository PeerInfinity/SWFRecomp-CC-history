package {
  import flash.display.*;
  // LOW stroke limits that the wave-2 captures leave open. No caps. 1200 x 1500, 100 x 100 cells.
  // Rows 0-3: thick curves (width 8, then 12) p0 -> p1 = (24, 0), control (12 + s, b): b = 5 .. 16, s = 0 or 6 (turns of 45 to 110 degrees, bends of 5 to 16).
  // Rows 4-5: strongly bent curves whose halves turn by 95 to 110 degrees: control (12 + s, 40), s = 14 + 2 col.
  // Rows 6-11: round joins of turn 91 + 4 col degrees (three arcs), first leg at 0, 15, 30, 45, 60, 75 degrees, width 24.
  // Rows 12-13: the same at width 40, first leg at 45 and 30 degrees.
  // Row 14: filled cubics (0, 0) (d, 0) (12 - d, h) (12, h), d = 4, h = 44 + 1.8 col: after one halving |p3 - 3 c2 + 3 c1 - p0| is
  // h / 4 = 11 .. 16 px, the range in which a cubic stops being halved.
  [SWF(width="1200", height="1500", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    public function Test() {
      stage.quality = "low";
      var g:Graphics = graphics, c:int, r:int, x:int, y:int;
      for (r = 0; r < 4; r++) for (c = 0; c < 12; c++) {
        x = c * 100 + 38; y = r * 100 + 40;
        g.lineStyle(r < 2 ? 8 : 12, 0, 1, false, "normal", "none", "round");
        g.moveTo(x, y); g.curveTo(x + 12 + (r % 2) * 6, y + 5 + c, x + 24, y);
      }
      for (r = 4; r < 6; r++) for (c = 0; c < 12; c++) {
        x = c * 100 + 30; y = r * 100 + 30;
        g.lineStyle(r == 4 ? 6 : 10, 0, 1, false, "normal", "none", "round");
        g.moveTo(x, y); g.curveTo(x + 26 + 2 * c, y + 40, x + 24, y);
      }
      for (r = 6; r < 14; r++) for (c = 0; c < 12; c++) {
        x = c * 100 + 50; y = r * 100 + 50;
        var a:Number = [0, 15, 30, 45, 60, 75, 45, 30][r - 6] * Math.PI / 180, b:Number = a + (91 + 4 * c) * Math.PI / 180;
        g.lineStyle(r < 12 ? 24 : 40, 0, 1, false, "normal", "none", "round");
        g.moveTo(x - Math.round(36 * Math.cos(a)), y - Math.round(36 * Math.sin(a))); g.lineTo(x, y);
        g.lineTo(x + Math.round(36 * Math.cos(b)), y + Math.round(36 * Math.sin(b)));
      }
      g.lineStyle();
      for (c = 0; c < 12; c++) {
        x = c * 100 + 40; y = 1420; var h:Number = 44 + 1.8 * c;
        g.beginFill(0); g.moveTo(x, y); g.cubicCurveTo(x + 4, y, x + 8, y + h, x + 12, y + h); g.lineTo(x, y); g.endFill();
      }
      trace("ok");
    }
  }
}
