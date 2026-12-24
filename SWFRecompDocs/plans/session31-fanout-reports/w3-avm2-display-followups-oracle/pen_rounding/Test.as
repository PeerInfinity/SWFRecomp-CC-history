package {
    import flash.display.*;

    // Which twip does each drawing method's coordinate go to? Bounds only.
    // 1/80 px steps: k/80 px = k/4 twip, so every fourth pair is an exact half twip.
    [SWF(width="200", height="200")]
    public class Test extends Sprite {
        private function b(name:String, v:Number, f:Function):void {
            var s:Shape = new Shape();
            s.graphics.beginFill(0);
            f(s.graphics, v);
            trace(name + " " + v + ": " + s.getBounds(s));
        }
        public function Test() {
            for each (var v:Number in [0.0125, 0.025, 0.0375, 0.075, 0.125, 0.175, 9.325, 9.33, 9.375,
                                       -0.025, -0.075, -0.125, -9.33, -9.325]) {
                b("moveTo", v, function(g:Graphics, v:Number):void { g.moveTo(v, v); g.lineTo(20, 0); g.lineTo(20, 20); });
                b("lineTo", v, function(g:Graphics, v:Number):void { g.moveTo(20, 0); g.lineTo(v, v); g.lineTo(20, 20); });
                b("curveTo anchor", v, function(g:Graphics, v:Number):void { g.moveTo(20, 0); g.curveTo(20, 20, v, v); });
                b("curveTo control", v, function(g:Graphics, v:Number):void { g.moveTo(20, 0); g.curveTo(v - 20, 10, 20, 20); });
                b("cubicCurveTo anchor", v, function(g:Graphics, v:Number):void { g.moveTo(20, 0); g.cubicCurveTo(20, 10, 20, 20, v, v); });
                b("cubicCurveTo control", v, function(g:Graphics, v:Number):void { g.moveTo(20, 0); g.cubicCurveTo(v - 20, 5, v - 20, 15, 20, 20); });
                b("drawPath", v, function(g:Graphics, v:Number):void {
                    g.drawPath(Vector.<int>([1, 2, 2, 3]), Vector.<Number>([v, v, 20, 0, 20, 20, v - 5, 10, v, v])); });
                // Is the far edge round(v + w), or round(v) + round(w)?
                b("drawRect 0.03", v, function(g:Graphics, v:Number):void { g.drawRect(v, v, 0.03, 10.02); });
                b("drawRect 10.02", v, function(g:Graphics, v:Number):void { g.drawRect(v, v, 10.02, 10.03); });
                b("drawEllipse", v, function(g:Graphics, v:Number):void { g.drawEllipse(v, v, 10.02, 10.03); });
                b("drawRoundRect", v, function(g:Graphics, v:Number):void { g.drawRoundRect(v, v, 10.02, 10.03, 4.03, 4.03); });
                b("drawRoundRectComplex", v, function(g:Graphics, v:Number):void { g.drawRoundRectComplex(v, v, 10.02, 10.03, 1.03, 2.03, 3.03, 4.03); });
                b("drawCircle centre", v, function(g:Graphics, v:Number):void { g.drawCircle(v, v, 10); });
                b("drawCircle radius", v, function(g:Graphics, v:Number):void { g.drawCircle(5, 5, 10 + v); });
                b("drawTriangles", v, function(g:Graphics, v:Number):void { g.drawTriangles(Vector.<Number>([v, v, 20, 0, 20, 20])); });
            }
            // The same rule in the paint: HIGH shows a quarter pixel, and 5/80 px steps
            // at a scale of 16 make one twip 0.8 px wide.
            for (var i:int = 0; i < 12; i++) {
                var s:Shape = new Shape();
                s.graphics.beginFill(0x0000ff);
                if (i < 6) s.graphics.drawRect(0, 0, 1 + i / 80, 0.5);
                else { s.graphics.moveTo(0, 0); s.graphics.curveTo(2 + (i - 6) / 40, 0.25, 0, 0.5); }
                s.scaleX = s.scaleY = 16;
                s.x = 10 + (i >= 6 ? 90 : 0); s.y = 10 + (i % 6) * 14;
                addChild(s);
            }
            trace("// Done");
        }
    }
}
