package {
    import flash.display.*;
    import flash.geom.*;

    // Writes to rotationX, rotationY, scaleZ and a few combinations.
    [SWF(width="200", height="200")]
    public class Test extends Sprite {
        private function dump(name:String, s:Shape):void {
            var m3:Matrix3D = s.transform.matrix3D;
            trace(name + ": rx=" + s.rotationX + " ry=" + s.rotationY + " rz=" + s.rotationZ + " r=" + s.rotation
                + " sx=" + s.scaleX + " sy=" + s.scaleY + " sz=" + s.scaleZ + " z=" + s.z
                + " m=" + s.transform.matrix + " m3=" + (m3 ? m3.rawData : null)
                + " w=" + s.width + " h=" + s.height);
        }
        private function box():Shape {
            var s:Shape = new Shape();
            s.graphics.beginFill(0xff);
            s.graphics.drawRect(0, 0, 10, 10);
            s.x = 5; s.y = 6;
            addChild(s);
            return s;
        }
        public function Test() {
            dump("fresh", box());
            for each (var p:String in ["rotationX", "rotationY", "rotationZ", "scaleZ"])
                for each (var v:Number in [0, 1, 30, 200, 400, -190, NaN, Infinity]) {
                    var s:Shape = box();
                    s[p] = v;
                    dump(p + "=" + v, s);
                }
            s = box(); s.rotationX = 30; s.rotationY = 40; s.rotationZ = 50; dump("x,y,z", s);
            s = box(); s.rotationZ = 50; s.rotationY = 40; s.rotationX = 30; dump("z,y,x", s);
            s.scaleX = 2; dump("then scaleX=2", s);
            s.scaleZ = 3; dump("then scaleZ=3", s);
            s.rotation = 45; dump("then rotation=45", s);
            s = box(); s.scaleX = 2; s.scaleY = 3; s.rotationY = 30; dump("scaled, rotationY", s);
            s = box(); s.rotation = 20; s.rotationX = 30; dump("rotation=20, rotationX", s);
            s = box(); s.rotation = 400; dump("2D rotation=400", s);
            s.z = 0; dump("then z=0", s);
            s = box(); s.z = 0; s.rotation = 400; dump("3D rotation=400", s);
            for each (var m:Matrix in [new Matrix(1, 0, 0.5, 1, 5, 6), new Matrix(1, 0.5, 0, 1, 5, 6),
                                       new Matrix(2, 0, 1, 3, 5, 6), new Matrix(-1, 0, 0.5, 1, 5, 6)]) {
                s = box(); s.transform.matrix = m; s.rotationZ = 30; dump("skew " + m, s);
            }
            trace("// Done");
        }
    }
}
