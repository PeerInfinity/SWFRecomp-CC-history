package {
	import flash.display.*;
	import flash.geom.Matrix;
	// Row 1: circle, triangle, L-shape, rectangle filled at scale 0.4, at a .45 translation.
	// Row 2: 33x33 and 50x30 bitmaps at 0.4 and 0.2. Row 3: 256x256 at 1/20; scales 0.6, 0.8, 0.95.
	// Row 4: clip in a clip, .3 px translations on both, scale 0.4; 0.2 + 0.2; 0.25 + 0.25.
	[SWF(width="550", height="400", frameRate="12", backgroundColor="#FFFFFF")]
	public class Test extends Sprite {
		private function bmp(w:int, h:int):BitmapData {
			var b:BitmapData = new BitmapData(w, h, false, 0);
			for (var y:int = 0; y < h; y++) for (var x:int = 0; x < w; x++)
				b.setPixel(x, y, ((x * 37 + y * 11) & 255) << 16 | ((x * 5 + y * 61) & 255) << 8 | ((x ^ y) * 29 & 255));
			return b;
		}
		private function sh(b:BitmapData, kind:int, w:Number, h:Number, s:Number, x:Number, y:Number, p:Sprite):void {
			var q:Shape = new Shape(); var g:Graphics = q.graphics;
			g.beginBitmapFill(b, null, true, true);
			if (kind == 0) g.drawRect(0, 0, w, h);
			else if (kind == 1) g.drawCircle(w / 2, h / 2, w / 2);
			else if (kind == 2) { g.moveTo(0, 0); g.lineTo(w, 0); g.lineTo(0, h); g.lineTo(0, 0); }
			else { g.moveTo(0, 0); g.lineTo(w, 0); g.lineTo(w, h / 2); g.lineTo(w / 2, h / 2); g.lineTo(w / 2, h); g.lineTo(0, h); g.lineTo(0, 0); }
			g.endFill(); q.scaleX = q.scaleY = s; q.x = x; q.y = y; p.addChild(q);
		}
		public function Test() {
			var a:BitmapData = bmp(64, 64); var i:int;
			for (i = 0; i < 4; i++) sh(a, (i + 1) % 4, 200, 200, 0.4, 10.45 + i * 100, 10.45, this);
			var o:BitmapData = bmp(33, 33); var r:BitmapData = bmp(50, 30);
			sh(o, 0, 132, 132, 0.4, 10, 110, this); sh(o, 0, 330, 330, 0.2, 90, 110, this);
			sh(r, 0, 150, 120, 0.4, 180, 110, this); sh(r, 0, 300, 300, 0.2, 260, 110, this);
			sh(bmp(256, 256), 0, 1024, 1024, 0.05, 10, 210, this);
			sh(a, 0, 128, 128, 0.6, 80, 210, this); sh(a, 0, 96, 96, 0.8, 180, 210, this); sh(a, 0, 80, 80, 0.95, 280, 210, this);
			var t:Array = [0.3, 0.2, 0.25, 0.45];
			for (i = 0; i < 4; i++) {
				var c:Sprite = new Sprite(); c.x = 10 + i * 100 + t[i]; c.y = 310 + t[i]; addChild(c);
				sh(a, 0, 160, 160, 0.4, t[i], t[i], c);
			}
			trace("ok");
		}
	}
}
