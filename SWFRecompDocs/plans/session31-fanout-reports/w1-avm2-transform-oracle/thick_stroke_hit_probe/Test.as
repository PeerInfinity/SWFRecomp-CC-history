package {
    import flash.display.Shape;
    import flash.display.Sprite;

    // Where is a stroke hit when it is thicker than the outline it follows?
    // avm2/graphics_draw_graphics_data: a 255 px stroke around a 40 px square is
    // not hit at the centre. Each row of points runs through the centre, y = 30.
    public class Test extends Sprite {
        public function Test() {
            for each (var w:Number in [4, 30, 39, 40, 41, 60, 80, 81, 120, 255]) {
                for each (var caps:String in ["none", "round"]) {
                    for each (var kind:String in ["square", "open square", "line", "circle", "triangle"]) {
                        run(kind, w, caps);
                    }
                }
            }
            trace("// Done");
        }

        private function run(kind:String, w:Number, caps:String):void {
            var s:Shape = new Shape();
            s.graphics.lineStyle(w, 0, 1, false, "normal", caps, "round");
            switch (kind) {
                case "square":
                    s.graphics.drawRect(10, 10, 40, 40);
                    break;
                case "open square":
                    s.graphics.moveTo(10, 10);
                    s.graphics.lineTo(50, 10);
                    s.graphics.lineTo(50, 50);
                    s.graphics.lineTo(10, 50);
                    break;
                case "line":
                    s.graphics.moveTo(10, 30);
                    s.graphics.lineTo(50, 30);
                    break;
                case "circle":
                    s.graphics.drawCircle(30, 30, 20);
                    break;
                case "triangle":
                    s.graphics.moveTo(10, 10);
                    s.graphics.lineTo(50, 10);
                    s.graphics.lineTo(10, 50);
                    s.graphics.lineTo(10, 10);
                    break;
            }
            addChild(s);
            var hits:String = "";
            for (var x:int = -110; x <= 170; x += 10) {
                hits += s.hitTestPoint(x, 30, true) ? "#" : ".";
            }
            trace(kind + " " + w + " " + caps + ": " + hits);
            removeChild(s);
        }
    }
}
