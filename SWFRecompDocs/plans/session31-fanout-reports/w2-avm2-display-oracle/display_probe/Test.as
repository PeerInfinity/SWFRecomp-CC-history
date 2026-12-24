package {
    import flash.display.*;
    import flash.filters.*;
    import flash.geom.*;
    import flash.text.*;

    // What the s31 w2-avm2-display patch assumes without a capture.
    [SWF(width="200", height="200")]
    public class Test extends Sprite {
        private function t(name:String, f:Function):void {
            try { f(); } catch (e:*) { trace(name + " THREW " + e); }
        }
        private function px(b:BitmapData):String {
            var a:Array = [];
            for (var i:int = 0; i < b.width; i++) a.push(b.getPixel32(i, 0).toString(16));
            return a.join(",");
        }
        private function box(x:Number, y:Number, w:Number, h:Number):Shape {
            var s:Shape = new Shape();
            s.graphics.beginFill(0xff);
            s.graphics.drawRect(0, 0, w, h);
            s.x = x; s.y = y;
            addChild(s);
            return s;
        }
        public function Test() {
            // 1. pixelBounds on the stage: dropped fraction, floor, or clip?
            for each (var a:Array in [[-10.5, 0, 20.25, 20], [-0.75, 0, 65, 20], [3.3, 4.7, 5.5, 5.5],
                                      [190.5, 190.5, 30.25, 30.25], [-50, -50, 20, 20], [300, 300, 20, 20]]) {
                var s:Shape = box(a[0], a[1], a[2], a[3]);
                trace("pixelBounds " + a + ": " + s.transform.pixelBounds);
                removeChild(s);
            }
            var tf:TextField = new TextField();
            tf.text = "hello"; tf.x = 12.5; tf.y = 30.5;
            addChild(tf);
            trace("pixelBounds textfield, not drawn yet: " + tf.transform.pixelBounds);
            tf.textHeight;
            trace("pixelBounds textfield, laid out: " + tf.transform.pixelBounds);

            // 2. Invalid points in the methods the first probe left out.
            for each (var q:Number in [NaN, Infinity, 0x80000000, 4294967297, 1.6, -0.6]) points(q);

            // 3. rotationZ with a scale, a skew, and `rotation` on a 3D object.
            t("rotationZ", function():void {
                var s:Shape = box(5, 6, 10, 10);
                s.scaleX = 2; s.scaleY = 3;
                s.rotationZ = 30;
                trace("scaled: " + s.transform.matrix3D.rawData + " sx=" + s.scaleX + " sy=" + s.scaleY);
                s.rotation = 45;
                trace("then rotation=45: rz=" + s.rotationZ + " r=" + s.rotation + " m=" + s.transform.matrix);
                s = box(5, 6, 10, 10);
                s.transform.matrix = new Matrix(1, 0, 0.5, 1, 5, 6);
                s.rotationZ = 30;
                trace("skewed: " + s.transform.matrix3D.rawData);
                s = box(5, 6, 10, 10);
                s.rotationZ = NaN;
                trace("NaN: rz=" + s.rotationZ + " m=" + s.transform.matrix);
                s.rotationZ = 400;
                trace("400: rz=" + s.rotationZ + " r=" + s.rotation);
            });

            // 4. Pen coordinates between twips: nearest or truncated?
            for each (var v:Number in [9.31, 9.33, 9.34, 9.36, -9.33]) {
                s = new Shape();
                s.graphics.beginFill(0);
                s.graphics.moveTo(v, 0); s.graphics.lineTo(20, 0); s.graphics.lineTo(20, 20);
                trace("moveTo " + v + ": " + s.getBounds(s));
                s = new Shape();
                s.graphics.beginFill(0);
                s.graphics.drawRect(v, 0, 20, 20);
                trace("drawRect " + v + ": " + s.getBounds(s));
            }
            trace("// Done");
        }
        private function points(q:Number):void {
            t("points " + q, function():void {
                var src:BitmapData = new BitmapData(3, 1, true, 0xff112233), d:BitmapData;
                var r:Rectangle = new Rectangle(0, 0, 2, 1), p:Point = new Point(q, 0);
                d = new BitmapData(4, 1, true, 0xff000000);
                trace("pixelDissolve " + q + ": " + d.pixelDissolve(src, r, p, 1, 2) + " " + px(d));
                d = new BitmapData(4, 1, true, 0xff000000);
                d.applyFilter(src, r, p, new ColorMatrixFilter());
                trace("applyFilter " + q + ": " + px(d));
                d = new BitmapData(4, 1, true, 0xff000000);
                d.copyPixels(src, r, new Point(0, 0), new BitmapData(4, 1, true, 0x80ffffff), p, true);
                trace("copyPixels alphaPoint " + q + ": " + px(d));
                d = new BitmapData(4, 1, true, 0xff000000);
                trace("hitTest " + q + ": " + d.hitTest(p, 1, new Point(0, 0)) + " " + d.hitTest(new Point(0, 0), 1, p));
            });
        }
    }
}
