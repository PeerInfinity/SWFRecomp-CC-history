package {
    import flash.display.*;
    import flash.geom.*;

    // Areas two pixels wide or high and more, which Flash does write to, against
    // one-pixel ones; and what an invalid destPoint returns there.
    [SWF(width="100", height="100")]
    public class Test extends Sprite {
        private function run(name:String, r:Rectangle, p:Point, seed:int, n:int):void {
            var src:BitmapData = new BitmapData(4, 4, true, 0xff112233);
            var d:BitmapData = new BitmapData(4, 4, true, 0xff000000);
            var ret:int = d.pixelDissolve(src, r, p, seed, n), a:Array = [];
            for (var y:int = 0; y < 4; y++) for (var x:int = 0; x < 4; x++) a.push(d.getPixel32(x, y) == 0xff112233 ? 1 : 0);
            trace(name + " seed=" + seed + " n=" + n + ": " + ret + " " + a.join(""));
        }
        public function Test() {
            for each (var n:int in [0, 1, 2, 100])
                for each (var s:int in [0, 1, 7, -3]) {
                    run("1x1", new Rectangle(0, 0, 1, 1), new Point(0, 0), s, n);
                    run("2x1", new Rectangle(0, 0, 2, 1), new Point(0, 0), s, n);
                    run("1x3", new Rectangle(0, 0, 1, 3), new Point(0, 0), s, n);
                    run("2x2", new Rectangle(0, 0, 2, 2), new Point(0, 0), s, n);
                    run("2x2 clipped to 1x2", new Rectangle(0, 0, 2, 2), new Point(3, 0), s, n);
                    run("2x2 off the bitmap", new Rectangle(0, 0, 2, 2), new Point(9, 0), s, n);
                    run("0x2", new Rectangle(0, 0, 0, 2), new Point(0, 0), s, n);
                }
            for each (var q:Number in [NaN, Infinity, 0x80000000, 4294967297, 1.6, -0.6])
                run("3x3 at " + q, new Rectangle(0, 0, 3, 3), new Point(q, 0), 5, 100);
            trace("// Done");
        }
    }
}
