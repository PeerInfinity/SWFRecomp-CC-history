package {
	import flash.display.*;
	import flash.geom.*;
	// Linear ramps over spans of 700 px: does a new span start after 256 px, and is the translation of reflect and repeat cut to 1/256 px?
	// Trace: "<spread> <case> <row>: <blue of the 700 pixels, hex>", rows 0 to 3, read from BitmapData.draw. The shape starts at x = 0, 3 and 37.
	// Cases: w, h, angle in degrees, tx, ty of createGradientBox.
	public class Test extends Sprite {
		private var C:Array = [[700, 32, 0, 0, 0], [530, 32, 0, 11.35, 0], [96.45, 32, 0, 226.65, 0], [1501, 32, 0, -300, 0],
			[600, 600, 30, 20.15, 7.3], [408.5, 620.6, 60, 0.7, -40.45], [900, 900, 135, -101.15, -200], [333, 333, 210, 5.05, 1.95], [777, 777, 45, 0, 0], [612, 48, 180, 0.35, 0]];
		public function Test() {
			for each (var p:String in ["pad", "reflect", "repeat"]) for (var i:int = 0; i < C.length; i++) for each (var x0:int in [0, 3, 37]) {
				var c:Array = C[i], m:Matrix = new Matrix(), s:Shape = new Shape();
				m.createGradientBox(c[0], c[1], c[2] * Math.PI / 180, c[3], c[4]);
				s.graphics.beginGradientFill("linear", [0, 0xff], [1, 1], [0, 255], m, p);
				s.graphics.drawRect(x0, 0, 700 - x0, 4); s.graphics.endFill();
				var b:BitmapData = new BitmapData(700, 4, false, 0xffffff); b.draw(s);
				for (var y:int = 0; y < 4; y++) {
					var o:String = "";
					for (var x:int = 0; x < 700; x++) { var v:String = (b.getPixel(x, y) & 0xff).toString(16); o += v.length < 2 ? "0" + v : v; }
					trace(p, i + "/" + x0, y + ": " + o);
				}
			}
			trace("ok");
		}
	}
}
