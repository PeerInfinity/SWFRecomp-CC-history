package {
	import flash.display.*;
	import flash.filters.BlurFilter;
	import flash.geom.Matrix;
	// A blurred radial-gradient sprite drawn by BitmapData.draw at a whole-pixel offset (away3d's ripple brush), at quality LOW.
	// Trace: "<quality> <blur> <passes> <row>: <ARGB of the pixels>", 34 x 34 px.
	public class Test extends Sprite {
		public function Test() {
			for each (var q:String in ["low", "high"]) {
				stage.quality = q;
				for each (var c:Array in [[0, 1], [2, 3], [4, 1], [4, 3], [5, 3], [7.5, 2]]) {
					var s:Sprite = new Sprite(), m:Matrix = new Matrix();
					m.createGradientBox(20, 20, 0, -10, -10);
					s.graphics.beginGradientFill(GradientType.RADIAL, [0xffffff, 0x0000ff], [1, 0], [0, 255], m);
					s.graphics.drawCircle(0, 0, 10); s.graphics.endFill();
					if (c[0] > 0) s.filters = [new BlurFilter(c[0], c[0], c[1])];
					var b:BitmapData = new BitmapData(34, 34, true, 0);
					b.draw(s, new Matrix(1, 0, 0, 1, 17, 17));
					for (var y:int = 0; y < 34; y++) {
						var o:String = "";
						for (var x:int = 0; x < 34; x++) o += (b.getPixel32(x, y) + 0x100000000).toString(16).substr(1) + " ";
						trace(q, c[0], c[1], y + ": " + o);
					}
				}
			}
			trace("ok");
		}
	}
}
