package {
	import flash.display.*;
	import flash.geom.*;
	// BitmapData.draw of gradients: linear, radial, focal; opaque and translucent; into an opaque and a transparent bitmap.
	// Every 5th pixel of rows 7 and 31 is printed, then the bitmaps are shown.
	public class Test extends Sprite {
		private function hex(b:BitmapData, y:int):String {
			var s:String = "";
			for (var x:int = 0; x < 100; x += 5) s += " " + b.getPixel32(x, y).toString(16);
			return s;
		}
		public function Test() {
			var i:int = 0;
			for each (var tr:Boolean in [false, true]) for each (var a:Number in [1, .5]) for (var k:int = 0; k < 3; k++) {
				var m:Matrix = new Matrix(); m.createGradientBox(100, 50, k == 0 ? .3 : 0, 0, 0);
				var s:Shape = new Shape();
				s.graphics.beginGradientFill(k == 0 ? "linear" : "radial", [0xff2000, 0x20ff40, 0x0010ff], [a, a, 1], [0, 90, 255], m, "pad", "rgb", k == 2 ? .6 : 0);
				s.graphics.drawRect(0, 0, 100, 50);
				var b:BitmapData = new BitmapData(100, 50, tr, tr ? 0 : 0x808080);
				b.draw(s);
				trace(i, k, a, tr, hex(b, 7)); trace(i, hex(b, 31));
				var d:Bitmap = new Bitmap(b); d.x = 10 + i % 3 * 110; d.y = 10 + int(i / 3) * 60; addChild(d); i++;
			}
			trace("ok");
		}
	}
}
