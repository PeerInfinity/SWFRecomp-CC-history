package {
    import flash.display.*;

    // The tips of a thick outline's hole. Our one free number is where a point is
    // sampled, (-5, 8) twips from itself; AVM1 decides the tip of a circle's hole the
    // other way. Each row steps a twip at a time across one tip.
    [SWF(width="400", height="400")]
    public class Test extends Sprite {
        private function shape(kind:String):Shape {
            var s:Shape = new Shape();
            s.graphics.lineStyle(120, 0, 1, false, "normal", "none", "round");
            if (kind == "circle") s.graphics.drawCircle(0, 0, 20);
            else if (kind == "square") s.graphics.drawRect(-20, -20, 40, 40);
            else {
                s.graphics.moveTo(20, 0); s.graphics.curveTo(20, 20, 0, 20); s.graphics.curveTo(-20, 20, -20, 0);
                s.graphics.curveTo(-20, -20, 0, -20); s.graphics.curveTo(20, -20, 20, 0);
            }
            s.x = 200; s.y = 200;
            addChild(s);
            return s;
        }
        public function Test() {
            for each (var kind:String in ["square", "circle", "four curves"]) {
                var s:Shape = shape(kind), r:Number = kind == "circle" ? 40 : 20;
                for each (var d:Array in [[1, 0], [-1, 0], [0, 1], [0, -1]])
                    for each (var off:int in [-10, -5, -1, 0, 1, 5, 10]) {
                        var h:String = "";
                        for (var i:int = -40; i <= 40; i++)
                            h += s.hitTestPoint(200 + d[0] * (r + i / 20) + d[1] * off / 20,
                                                200 + d[1] * (r + i / 20) + d[0] * off / 20, true) ? "#" : ".";
                        trace(kind + " (" + d + ") " + off + " " + h);
                    }
                removeChild(s);
            }
            trace("// Done");
        }
    }
}
