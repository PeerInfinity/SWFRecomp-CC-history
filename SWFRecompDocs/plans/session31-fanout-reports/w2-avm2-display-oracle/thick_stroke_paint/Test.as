package {
    import flash.display.*;

    // Does the hole that hitTestPoint finds in a thick closed outline also show
    // when the line is painted? 400x400 stage, one shape per quarter.
    [SWF(width="400", height="400", backgroundColor="#ffffff")]
    public class Test extends Sprite {
        public function Test() {
            quarter(0, 0, "square", 120);
            quarter(200, 0, "circle", 120);
            quarter(0, 200, "triangle", 120);
            quarter(200, 200, "square", 60);
        }
        private function quarter(x:Number, y:Number, kind:String, w:Number):void {
            var s:Shape = new Shape();
            s.x = x + 70; s.y = y + 70;
            s.graphics.lineStyle(w, 0x0000ff, 1, false, "normal", "none", "round");
            if (kind == "square") s.graphics.drawRect(10, 10, 40, 40);
            else if (kind == "circle") s.graphics.drawCircle(30, 30, 20);
            else {
                s.graphics.moveTo(10, 10); s.graphics.lineTo(50, 10);
                s.graphics.lineTo(10, 50); s.graphics.lineTo(10, 10);
            }
            addChild(s);
        }
    }
}
