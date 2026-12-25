package {
	import flash.display.*;
	import flash.filters.*;
	import flash.geom.Matrix;
	// How a mask that is a bitmap (filter or cacheAsBitmap) cuts a turned object. 6 x 4 cells of 140 px, the card of s32's turned_vary at (38, 38) in its cell.
	// Columns: the mask is a circle with 0 = nothing special; 1 = BlurFilter 8; 2 = cacheAsBitmap; 3 = cacheAsBitmap and alpha .5; 4 = cacheAsBitmap, a horizontal ramp from alpha 0 to 1; 5 = BlurFilter 4 and alpha .5
	// Rows: 0 = card rotationX 50; 1 = card rotationY 45; 2 = flat card; 3 = flat card with cacheAsBitmap
	public class Test extends Sprite {
		private function card():Sprite {
			var s:Sprite = new Sprite();
			for (var i:int = 0; i < 16; i++) { s.graphics.beginFill((i + int(i / 4)) % 2 ? 0x3060c0 : 0xf0c030); s.graphics.drawRect(i % 4 * 16, int(i / 4) * 16, 16, 16); s.graphics.endFill(); }
			return s;
		}
		public function Test() {
			for (var r:int = 0; r < 4; r++) for (var k:int = 0; k < 6; k++) {
				var c:Sprite = card(), m:Shape = new Shape();
				if (k == 4) { var g:Matrix = new Matrix(); g.createGradientBox(44, 44, 0, 10, 10); m.graphics.beginGradientFill("linear", [0, 0], [0, 1], [0, 255], g); }
				else m.graphics.beginFill(0);
				m.graphics.drawCircle(32, 32, 22); m.graphics.endFill();
				if (k == 1) m.filters = [new BlurFilter(8, 8)]; if (k == 5) m.filters = [new BlurFilter(4, 4)];
				if (k >= 2 && k < 5) m.cacheAsBitmap = true; if (k == 3 || k == 5) m.alpha = .5;
				if (r == 0) c.rotationX = 50; if (r == 1) c.rotationY = 45; if (r == 3) c.cacheAsBitmap = true;
				c.x = m.x = k * 140 + 38; c.y = m.y = r * 140 + 38; addChild(c); addChild(m); c.mask = m;
			}
			trace("ok");
		}
	}
}
