package {
    import flash.display.*;
    import flash.geom.*;

    // A turned Sprite with a plain child (a flipped card), which turned_query left out,
    // and three more questions about turned objects.
    [SWF(width="400", height="400")]
    public class Test extends Sprite {
        private function box():Shape {
            var s:Shape = new Shape();
            s.graphics.beginFill(0xff); s.graphics.drawRect(0, 0, 40, 40);
            s.x = 50; s.y = 60;
            return s;
        }
        private function grid(o:DisplayObject):String {
            var h:String = "";
            for (var y:int = 40; y <= 130; y += 10) {
                for (var x:int = 30; x <= 130; x += 10) h += o.hitTestPoint(x, y, true) ? "#" : o.hitTestPoint(x, y, false) ? "+" : ".";
                h += " ";
            }
            return h;
        }
        public function Test() {
            var p:Sprite, s:Shape, o:Shape, i:int;
            for each (var k:String in ["rotationX", "rotationY", "z"]) {
                p = new Sprite(); addChild(p); s = box(); p.addChild(s); p[k] = 40;
                trace(k + " container: " + grid(p) + " size " + p.width + " " + p.height + " bounds " + p.getBounds(stage) + " " + p.getBounds(s));
                var under:Array = getObjectsUnderPoint(new Point(70, 80));
                trace("  under " + under.length + " pixel " + p.transform.pixelBounds);
                o = box(); o.x = 0; o.y = 0; addChild(o);
                var h:String = "";
                for (i = 0; i <= 60; i += 5) { o.x = i; h += p.hitTestObject(o) ? "#" : "."; }
                trace("  hitTestObject container " + h);
                h = "";
                for (i = 0; i <= 60; i += 5) { o.x = i; h += s.hitTestObject(o) ? "#" : "."; }
                trace("  hitTestObject child " + h);
                removeChild(o); removeChild(p);
            }
            // The size of a turned object in a parent whose scale is not a whole number.
            for each (var sc:Number in [0.37, 1.3, 2.7]) {
                p = new Sprite(); p.x = 21.35; p.scaleX = p.scaleY = sc; addChild(p);
                s = box(); s.rotationY = 40; p.addChild(s);
                trace("scale " + sc + " own " + s.width + " " + s.height + " parent " + p.width + " " + p.height + " in parent " + s.getBounds(p) + " stage " + s.getBounds(stage));
                removeChild(p);
            }
            // Behind the eye.
            s = box(); addChild(s); s.z = -500; trace("behind " + s.width + " " + s.getBounds(stage) + " " + s.localToGlobal(new Point(40, 40)) + " " + s.globalToLocal(new Point(70, 70)));
            s.z = 0; s.rotationX = 90; trace("edge on " + s.width + " " + s.height + " " + s.getBounds(stage) + " " + s.globalToLocal(new Point(70, 70)));
            trace("// Done");
        }
    }
}
