package {
	import flash.display.*;
	import flash.filters.DisplacementMapFilter;
	import flash.geom.Point;
	// 60 x 60 cells on a 6 x 4 grid of 110 px. Rows: map 0..255 color, map 0..255 ignore, map 100..156 color, map 100..156 ignore.
	// Columns: scale (15, 15), (16, 16), (50, 50), (15, -15), (50, 0), (0, 16).
	public class Test extends Sprite {
		private function map(lo:int, hi:int):BitmapData {
			var b:BitmapData = new BitmapData(40, 40, false, 0);
			for (var y:int = 0; y < 40; y++) for (var x:int = 0; x < 40; x++)
				b.setPixel(x, y, (lo + (hi - lo) * x / 39) << 16 | (lo + (hi - lo) * y / 39));
			return b;
		}
		public function Test() {
			var src:BitmapData = new BitmapData(40, 40, false, 0x204080);
			for (var y:int = 0; y < 40; y++) for (var x:int = 0; x < 40; x++)
				src.setPixel(x, y, x < 2 || y < 2 || x > 37 || y > 37 ? 0x00c000 : ((x >> 2) + (y >> 2)) & 1 ? 0xf0e020 : 0x2040a0 + x * 3);
			var scales:Array = [[15, 15], [16, 16], [50, 50], [15, -15], [50, 0], [0, 16]];
			for (var r:int = 0; r < 4; r++) for (var c:int = 0; c < 6; c++) {
				var m:BitmapData = r < 2 ? map(0, 255) : map(100, 156);
				var b:Bitmap = new Bitmap(src);
				b.x = 35 + c * 110; b.y = 35 + r * 110;
				b.filters = [new DisplacementMapFilter(m, new Point(0, 0), 1, 4, scales[c][0], scales[c][1], r & 1 ? "ignore" : "color", 0xff0000, 1)];
				addChild(b);
			}
			trace("ok");
		}
	}
}
