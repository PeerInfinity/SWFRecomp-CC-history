package {
    import flash.display.*;

    // The hole of a thick closed CURVE. In thick_stroke_paint each quadratic of a
    // circle gives a hole edge that bows inwards, 35 to 40 px from the centre where
    // the true offset curve is 40 px away everywhere.
    [SWF(width="600", height="600", backgroundColor="#ffffff")]
    public class Test extends Sprite {
        private function cell(i:int, w:Number, f:Function):void {
            var s:Shape = new Shape();
            s.x = (i % 3) * 200 + 100; s.y = int(i / 3) * 200 + 100;
            s.graphics.lineStyle(w, 0x0000ff, 1, false, "normal", "none", "round");
            f(s.graphics);
            addChild(s);
        }
        public function Test() {
            // Circles of radius 20 at three widths, one of radius 10.
            for (var i:int = 0; i < 3; i++)
                cell(i, [60, 90, 150][i], function(g:Graphics):void { g.drawCircle(0, 0, 20); });
            cell(3, 100, function(g:Graphics):void { g.drawCircle(0, 0, 10); });
            // The same outline from 8, 16 and 64 straight sides.
            for each (var n:int in [8, 16, 64])
                cell(n == 8 ? 4 : n == 16 ? 5 : 6, 120, function(g:Graphics):void {
                    for (var k:int = 0; k <= n; k++) {
                        var a:Number = 2 * Math.PI * k / n;
                        if (k == 0) g.moveTo(20, 0); else g.lineTo(20 * Math.cos(a), 20 * Math.sin(a));
                    }
                });
            // One quadratic closed by a line, and one of four quadratics.
            cell(7, 120, function(g:Graphics):void { g.moveTo(-20, 0); g.curveTo(0, 60, 20, 0); g.lineTo(-20, 0); });
            cell(8, 120, function(g:Graphics):void {
                g.moveTo(20, 0); g.curveTo(20, 20, 0, 20); g.curveTo(-20, 20, -20, 0);
                g.curveTo(-20, -20, 0, -20); g.curveTo(20, -20, 20, 0); });
        }
    }
}
