package {
    import flash.display.*;

    // How many quadratics does Flash make of a cubic? The hole of a thick outline shows
    // each joint. The same cubic at four sizes, then an S, a loop and a flat one.
    [SWF(width="800", height="600", backgroundColor="#ffffff")]
    public class Test extends Sprite {
        private function cell(i:int, k:Number, c:Array):void {
            var s:Shape = new Shape();
            s.x = (i % 4) * 200 + 100; s.y = int(i / 4) * 200 + 100;
            s.graphics.lineStyle(120, 0x0000ff, 1, false, "normal", "none", "round");
            s.graphics.moveTo(c[0] * k, c[1] * k);
            s.graphics.cubicCurveTo(c[2] * k, c[3] * k, c[4] * k, c[5] * k, c[6] * k, c[7] * k);
            s.graphics.lineTo(c[0] * k, c[1] * k);
            addChild(s);
        }
        public function Test() {
            var u:Array = [-20, 0, -20, 30, 20, 30, 20, 0];
            cell(0, 0.25, u); cell(1, 0.5, u); cell(2, 1, u); cell(3, 1.4, u);
            cell(4, 1, [-20, 0, -10, 30, 10, -30, 20, 0]);
            cell(5, 1, [-20, 0, 30, 30, -30, 30, 20, 0]);
            cell(6, 1, [-20, 0, -7, 4, 7, 4, 20, 0]);
            cell(7, 1, [-20, 0, -20, 11, -11, 20, 0, 20]);
            cell(8, 1, [-20, 0, -20, 5, 0, 30, 20, 0]);
        }
    }
}
