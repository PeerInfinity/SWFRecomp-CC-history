package {
    import flash.display.*;
    import flash.geom.*;

    // Bounds, points and hits of turned objects, and pixelDissolve on larger areas.
    [SWF(width="200", height="200")]
    public class Test extends Sprite {
        private function box():Shape {
            var s:Shape = new Shape();
            s.graphics.beginFill(0xff); s.graphics.drawRect(0, 0, 40, 40);
            s.x = 50; s.y = 60;
            return s;
        }
        private function report(name:String, s:DisplayObject, p:DisplayObjectContainer):void {
            trace(name + ": bounds self " + s.getBounds(s) + " parent " + s.getBounds(p) + " stage " + s.getBounds(stage)
                + " rect " + s.getRect(stage) + " pixel " + s.transform.pixelBounds);
            trace("  parent w=" + p.width + " h=" + p.height + " l2g " + s.localToGlobal(new Point(40, 40))
                + " g2l " + s.globalToLocal(new Point(70, 70)));
            var h:String = "";
            for (var y:int = 40; y <= 120; y += 10) {
                for (var x:int = 30; x <= 120; x += 10) h += s.hitTestPoint(x, y, true) ? "#" : s.hitTestPoint(x, y, false) ? "+" : ".";
                h += " ";
            }
            trace("  " + h);
        }
        private function dissolve(w:int, h:int, seed:int, n:int):void {
            var a:BitmapData = new BitmapData(w, h, false, 0), b:BitmapData = new BitmapData(w, h, false, 1);
            var out:String = "", last:int = seed;
            for (var i:int = 0; i < 4; i++) {
                last = a.pixelDissolve(b, b.rect, new Point(0, 0), last, n);
                out += " " + last + ":";
                var c:uint = 0;
                for (var y:int = 0; y < h; y++) for (var x:int = 0; x < w; x++) if (a.getPixel(x, y)) c = (c * 31 + y * w + x) >>> 0;
                out += c;
            }
            trace("dissolve " + w + "x" + h + " seed " + seed + " n " + n + out);
        }
        public function Test() {
            var s:Shape, p:Sprite;
            for each (var k:String in ["rotationX", "rotationY"])
                for each (var v:Number in [30, 60, 120]) {
                    p = new Sprite(); addChild(p); s = box(); p.addChild(s); s[k] = v;
                    report(k + " " + v, s, p); removeChild(p);
                }
            p = new Sprite(); addChild(p); s = box(); p.addChild(s); s.z = 100; report("z 100", s, p); removeChild(p);
            p = new Sprite(); addChild(p); s = box(); p.addChild(s); p.rotationY = 30; report("parent 30", s, p);
            s.rotationX = 30; report("both", s, p); removeChild(p);
            p = new Sprite(); p.x = 20; p.scaleX = 2; addChild(p); s = box(); s.x = 10; p.addChild(s); s.rotationY = 40; report("scaled parent", s, p); removeChild(p);
            for each (var d:Array in [[4, 4], [5, 3], [3, 5], [7, 7], [8, 8], [9, 9], [16, 16], [17, 5], [33, 33], [2, 9], [64, 48]])
                for each (var seed:int in [0, 1, 5, 1000, -3])
                    dissolve(d[0], d[1], seed, Math.max(1, d[0] * d[1] / 5));
            trace("// Done");
        }
    }
}
