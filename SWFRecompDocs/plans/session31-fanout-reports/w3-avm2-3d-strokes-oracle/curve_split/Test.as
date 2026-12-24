package {
    import flash.display.*;

    // Which turn makes Flash cut a quadratic in two before it offsets it? A turn of
    // 90 degrees is not cut and one of 143 is. One quadratic, closed by a line, turning
    // by 95 to 140 degrees; then curves that are not symmetric; all 120 px thick.
    [SWF(width="800", height="600", backgroundColor="#ffffff")]
    public class Test extends Sprite {
        private function cell(i:int, f:Function):void {
            var s:Shape = new Shape();
            s.x = (i % 4) * 200 + 100; s.y = int(i / 4) * 200 + 100;
            s.graphics.lineStyle(120, 0x0000ff, 1, false, "normal", "none", "round");
            f(s.graphics);
            addChild(s);
        }
        public function Test() {
            var i:int = 0;
            for each (var turn:Number in [95, 105, 115, 120, 125, 135, 140])
                cell(i++, function(g:Graphics):void {
                    g.moveTo(-20, 0);
                    g.curveTo(0, 20 * Math.tan(turn * Math.PI / 360), 20, 0);
                    g.lineTo(-20, 0);
                });
            // One arm longer than the other, both ways round.
            cell(i++, function(g:Graphics):void { g.moveTo(-20, 0); g.curveTo(10, 30, 20, 0); g.lineTo(-20, 0); });
            cell(i++, function(g:Graphics):void { g.moveTo(-20, 0); g.curveTo(-10, 30, 20, 0); g.lineTo(-20, 0); });
            cell(i++, function(g:Graphics):void { g.moveTo(-20, 0); g.curveTo(20, 5, 20, 20); g.lineTo(-20, 0); });
            // The same curve backwards.
            cell(i++, function(g:Graphics):void { g.moveTo(20, 20); g.curveTo(20, 5, -20, 0); g.lineTo(20, 20); });
            // A cubic.
            cell(i++, function(g:Graphics):void { g.moveTo(-20, 0); g.cubicCurveTo(-20, 30, 20, 30, 20, 0); g.lineTo(-20, 0); });
        }
    }
}
