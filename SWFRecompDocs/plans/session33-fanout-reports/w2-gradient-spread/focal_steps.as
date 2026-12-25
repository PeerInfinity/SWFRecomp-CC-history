package {
	import flash.display.*;
	import flash.geom.*;
	// 1. Focal ramps far from their middle: Flash seems to add a rounded step from pixel to pixel (radial_spread, cells 5 and 6). In which unit, and how many pixels at a time?
	//    The radial cells are the control: the same walk, but no such drift was seen.
	// 2. An object's translation of either sign in BitmapData.draw at HIGH and at LOW: cut to 1/4 px toward zero at HIGH, rounded to a whole px (x.5 down) at LOW?
	// Ramp 0x000000 -> 0x0000ff over ratios 0..255, repeat, so blue = the ramp entry. Bitmap 512 x 4 px.
	// Trace: "<quality> <cell> <row>: <blue of the 512 pixels, hex>". A cell: type, size, tx, ty of createGradientBox, focal ratio, then tx, ty of the draw matrix.
	// focal_steps.swf was assembled by make_focal_steps.py, statement by statement the same.
	public class Test extends Sprite {
		private var F:Array = [
			["radial", 33, 410, 3, -.75, 0, 0], ["radial", 33, -410, 3, -.75, 0, 0], ["radial", 33, 410, 3, .75, 0, 0], ["radial", 33, 410, 3, -.5, 0, 0],
			["radial", 37, 900, 9, -.25, 0, 0], ["radial", 41, -700, -30, .25, 0, 0], ["radial", 80, 100, -30, .5, 0, 0], ["radial", 100.5, 1500, 0, .9, 0, 0],
			["radial", 57, 200, 100, -.6, 0, 0], ["radial", 640, 300, 0, .75, 0, 0], ["radial", 33, 410, 3, 0, 0, 0], ["radial", 57, -900, 100, 0, 0, 0]];
		private var Q:Array = [
			["linear", 37, 2, 0, 0, -.9, 0], ["linear", 37, 2, 0, 0, -.65, 0], ["linear", 37, 2, 0, 0, -.5, 0], ["linear", 37, 2, 0, 0, -.3, 0], ["linear", 37, 2, 0, 0, -.15, 0],
			["linear", 37, 2, 0, 0, .15, 0], ["linear", 37, 2, 0, 0, .3, 0], ["linear", 37, 2, 0, 0, .5, 0], ["linear", 37, 2, 0, 0, .65, 0], ["linear", 37, 2, 0, 0, .9, 0], ["linear", 37, 2, 0, 0, -3.35, 0],
			["radial", 37, 2, -9, 0, -.65, -.3], ["radial", 37, 2, -9, 0, .65, .9], ["radial", 37, 2, -9, .5, -1.5, 1.5]];
		private function run(c:Array, q:String, i:int):void {
			var m:Matrix = new Matrix(), s:Shape = new Shape();
			m.createGradientBox(c[1], c[1], 0, c[2], c[3]);
			s.graphics.beginGradientFill(c[0], [0, 0xff], [1, 1], [0, 255], m, "repeat", "rgb", c[4]);
			s.graphics.drawRect(-200, -200, 1000, 400); s.graphics.endFill();
			var b:BitmapData = new BitmapData(512, 4, false, 0xffffff); b.draw(s, new Matrix(1, 0, 0, 1, c[5], c[6]));
			for (var y:int = 0; y < 4; y++) {
				var o:String = "";
				for (var x:int = 0; x < 512; x++) o += ((b.getPixel(x, y) & 0xff) + 256).toString(16).substr(1);
				trace(q, i, y + ": " + o);
			}
		}
		public function Test() {
			var i:int;
			stage.quality = "high"; for (i = 0; i < F.length; i++) run(F[i], "focal", i);
			for (i = 0; i < Q.length; i++) run(Q[i], "high", i);
			stage.quality = "low"; for (i = 0; i < Q.length; i++) run(Q[i], "low", i);
			trace("ok");
		}
	}
}
