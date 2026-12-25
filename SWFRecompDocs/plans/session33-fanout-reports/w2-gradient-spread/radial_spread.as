package {
	import flash.display.*;
	import flash.geom.*;
	// 1. Radial and focal ramps: does BitmapData.draw scale the translation of reflect and repeat by 255/256, and is it rounded to 1/256 px?
	// 2. Linear ramps: a NEGATIVE translation with half twips (cut toward zero, or down?), and a scaled or turned draw (is the 1/256 px rounding before or after the object's matrix?).
	// Ramp 0x000000 -> 0x0000ff over ratios 0..255, so blue = the ramp entry. Shape and bitmap are 96 x 8 px.
	// Trace: "<spread> <cell> <row>: <blue of the 96 pixels, hex>". A cell: type, w, h, angle in degrees, tx, ty of createGradientBox, focal ratio, then a, b, c, d, tx, ty of the draw matrix.
	// radial_spread.swf was assembled by make_radial_spread.py, statement by statement the same.
	public class Test extends Sprite {
		private var C:Array = [
			["radial", 40, 40, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0], ["radial", 40, 40, 0, 200, 0, 0, 1, 0, 0, 1, 0, 0], ["radial", 61, 61, 0, -300, -5, 0, 1, 0, 0, 1, 0, 0],
			["radial", 90, 50, 30, 20.35, 7.3, 0, 1, 0, 0, 1, 0, 0], ["radial", 640, 640, 0, -271, -316, 0, 1, 0, 0, 1, 0, 0], ["radial", 80, 80, 0, 100, -30, .5, 1, 0, 0, 1, 0, 0],
			["radial", 33, 33, 0, 410, 3, -.75, 1, 0, 0, 1, 0, 0], ["radial", 60, 60, 0, 150, 0, 0, 1.5, 0, 0, 1.5, 0, 0],
			["linear", 96.45, 32, 0, -226.65, 0, 0, 1, 0, 0, 1, 0, 0], ["linear", 333, 333, 30, -405.075, -140.225, 0, 1, 0, 0, 1, 0, 0], ["linear", 45.25, 45.25, 45, -60.15, -33.4, 0, 1, 0, 0, 1, 0, 0],
			["linear", 37, 41, 0, 2, 2, 0, 3, 0, 0, 3, 0, 0], ["linear", 50, 50, 90, 11.35, 1.15, 0, 7, 0, 0, 7, 0, 0], ["linear", 65, 65, 20, 13.45, 2.55, 0, 2.5, 1.25, -1.25, 2.5, 3.35, -.65],
			["linear", 530, 32, 0, -200.35, 0, 0, 1, 0, 0, 1, .35, 0], ["linear", 700, 32, 0, -100.05, 0, 0, 12.8, 0, 0, 12.8, -1.05, 0]];
		public function Test() {
			for each (var p:String in ["pad", "reflect", "repeat"]) for (var i:int = 0; i < C.length; i++) {
				var c:Array = C[i], m:Matrix = new Matrix(), s:Shape = new Shape();
				m.createGradientBox(c[1], c[2], c[3] * Math.PI / 180, c[4], c[5]);
				s.graphics.beginGradientFill(c[0], [0, 0xff], [1, 1], [0, 255], m, p, "rgb", c[6]);
				s.graphics.drawRect(-200, -200, 400, 400); s.graphics.endFill();
				var b:BitmapData = new BitmapData(96, 8, false, 0xffffff); b.draw(s, new Matrix(c[7], c[8], c[9], c[10], c[11], c[12]));
				for (var y:int = 0; y < 8; y++) {
					var o:String = "";
					for (var x:int = 0; x < 96; x++) o += ((b.getPixel(x, y) & 0xff) + 256).toString(16).substr(1);
					trace(p, i, y + ": " + o);
				}
			}
			trace("ok");
		}
	}
}
