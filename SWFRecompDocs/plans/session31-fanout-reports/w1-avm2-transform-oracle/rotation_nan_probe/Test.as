package {
    import flash.display.Sprite;
    import flash.geom.Matrix;

    // What does `rotation = NaN` do to a matrix? avm2/displayobject_rotation_nan_mirrored
    // shows Flash leaving (-1,0,0,1) alone but rebuilding (-2,0,0,3).
    public class Test extends Sprite {
        private static const M:Array = [
            [1, 0, 0, 1], [-1, 0, 0, 1], [1, 0, 0, -1], [-1, 0, 0, -1],
            [-1, 0, 0, 2], [-2, 0, 0, 1], [-2, 0, 0, 2], [-2, 0, 0, 3], [-1, 0, 0, 0.5], [-0.5, 0, 0, 1],
            [2, 0, 0, -3], [-2, 0, 0, -3],
            [0, 1, 1, 0], [0, 1, -1, 0], [0, -1, 1, 0], [0, 2, 3, 0],
            [0.6, 0.8, -0.8, 0.6], [0.6, 0.8, 0.8, -0.6], [-0.6, 0.8, 0.8, 0.6]
        ];

        public function Test() {
            for each (var value:Number in [NaN, 0, 360]) {
                trace("// rotation = " + value);
                for each (var m:Array in M) {
                    var s:Sprite = make(m);
                    var before:String = props(s);
                    s.rotation = value;
                    trace(m + " | " + before + " -> " + entries(s) + " | " + props(s));
                    s = make(m);
                    s.rotation = value;
                    trace("  unread first -> " + entries(s));
                }
            }
            trace("// scaleX = NaN, scaleY = NaN");
            for each (m in M) {
                s = make(m);
                s.scaleX = NaN;
                var t:Sprite = make(m);
                t.scaleY = NaN;
                trace(m + " -> " + entries(s) + " | " + entries(t));
            }
            trace("// Done");
        }

        private function make(m:Array):Sprite {
            var s:Sprite = new Sprite();
            s.transform.matrix = new Matrix(m[0], m[1], m[2], m[3]);
            return s;
        }

        private function props(s:Sprite):String {
            return s.scaleX + " " + s.scaleY + " " + s.rotation;
        }

        private function entries(s:Sprite):String {
            var m:Matrix = s.transform.matrix;
            return (m.a * 65536) + " " + (m.b * 65536) + " " + (m.c * 65536) + " " + (m.d * 65536);
        }
    }
}
