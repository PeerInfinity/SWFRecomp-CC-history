package {
	import flash.display.*;
	import flash.geom.*;
	// REFLECT and REPEAT linear ramps, straight and turned (the picture shows the last one, repeat). Ramp 0x000000 -> 0x0000ff over ratios 0..255, so blue = the ramp entry.
	// 6 x 7 cells of 80 x 60 px. In each cell: BitmapData.draw of the shape (48 x 24, at 4, 4), and the shape itself on the stage (at 4, 32).
	// Trace: "<spread> <cell> <row>: <blue of the 48 pixels, hex>" for every row, read from the BitmapData. The cells are the list C: w, h, angle in degrees, tx, ty.
	// The last cells use a Matrix with small whole ratios instead of createGradientBox: a, b, c, d (px of the box per unit), tx, ty.
	public class Test extends Sprite {
		private var C:Array = [
			[32, 32, 90, 0, 0], [32, 32, 180, 0, 0], [32, 32, 270, 0, 0], [40, 24, 90, 0, 0], [40, 24, 180, 0, 0], [50, 50, 90, 3, 1],
			[32, 32, 45, 0, 0], [64, 64, 45, 0, 0], [48, 24, 45, 0, 0], [32, 32, 135, 0, 0], [32, 32, 225, 0, 0], [32, 32, 315, 0, 0],
			[25, 25, 36.86989764584402, 0, 0], [50, 50, 36.86989764584402, 0, 0], [40, 40, 53.13010235415598, 0, 0], [65, 65, 22.619864948040426, 0, 0], [20, 20, 30, 0, 0], [40, 40, 60, 0, 0],
			[64, 16, 0, 0, 0], [64, 16, 0, 5, 3], [100, 30, 90, -10, -4], [30, 60, 45, 7, 2], [128, 128, 45, -20, -30], [80, 80, 135, -8, -9],
			[32, 32, 90, .5, .5], [32, 32, 45, .5, 0], [32, 32, 180, .25, 0], [48, 48, 90, 0, .5], [37, 41, 90, 2, 2], [37, 41, 180, 2, 2]];
		private var M:Array = [[32, 16, -16, 32, 24, 12], [64, 64, -64, 64, 24, 12], [24, 48, -48, 24, 24, 12], [40, -30, 30, 40, 24, 12], [-32, 16, 16, 32, 24, 12], [60, 20, -20, 60, 24, 12],
			[32, 0, 16, 32, 24, 12], [32, 16, 0, 32, 24, 12], [0, 32, 32, 0, 24, 12], [50, 25, 10, 40, 24, 12], [20, 60, -60, 20, 24, 12], [16, 48, -48, 16, 24, 12]];
		public function Test() {
			for each (var p:String in ["reflect", "repeat"]) run(p);
			trace("ok");
		}
		private function run(q:String):void {
			while (numChildren) removeChildAt(0);
			for (var i:int = 0; i < C.length + M.length; i++) {
				var m:Matrix = new Matrix(), c:Array;
				if (i < C.length) { c = C[i]; m.createGradientBox(c[0], c[1], c[2] * Math.PI / 180, c[3], c[4]); }
				else { c = M[i - C.length]; m = new Matrix(c[0] / 1638.4, c[1] / 1638.4, c[2] / 1638.4, c[3] / 1638.4, c[4], c[5]); }
				var s:Shape = new Shape();
				s.graphics.beginGradientFill("linear", [0, 0xff], [1, 1], [0, 255], m, q);
				s.graphics.drawRect(0, 0, 48, 24); s.graphics.endFill();
				var b:BitmapData = new BitmapData(48, 24, false, 0xffffff); b.draw(s);
				for (var y:int = 0; y < 24; y++) {
					var o:String = "";
					for (var x:int = 0; x < 48; x++) { var v:String = (b.getPixel(x, y) & 0xff).toString(16); o += v.length < 2 ? "0" + v : v; }
					trace(q, i, y + ": " + o);
				}
				var k:Bitmap = new Bitmap(b); k.x = i % 6 * 80 + 4; k.y = int(i / 6) * 60 + 4; addChild(k);
				s.x = k.x; s.y = k.y + 28; addChild(s);
			}
		}
	}
}
