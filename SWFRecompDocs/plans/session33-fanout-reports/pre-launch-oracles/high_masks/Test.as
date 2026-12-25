package {
	import flash.display.*;
	import flash.filters.*;
	import flash.geom.*;
	// Edges of masks. 8 x 4 cells of 100 px; the lower two rows repeat the upper two over a dark blue ground (0x203050). Content is red unless named.
	// 0 triangle mask, rect      1 circle mask, rect          2 the same triangle as mask and content   3 rect mask at (.3, .55), size 40.4 x 30.7
	// 4 circle mask, circle content moved by (6.3, 4.6)       5 circle mask, in a parent with a triangle mask      6 mask of two overlapping circles in two fills    7 circle mask, content alpha .5
	// 8 circle mask, checked bitmap     9 circle mask, bitmap turned 20 degrees, smoothed      10 circle mask, two fills that meet on a diagonal     11 circle mask, thick stroke
	// 12 scrollRect (.4, .6, 40.3, 30.2)      13 scrollRect in a clip turned 20 degrees      14 circle mask that is a stroke only (no fill)    15 triangle mask, content with BlurFilter 6
	public class Test extends Sprite {
		private function tri(o:Object, c:uint = 0xff0000):void { var g:Graphics = o.graphics; g.beginFill(c); g.moveTo(5.3, 7.1); g.lineTo(61.7, 22.4); g.lineTo(18.2, 63.9); g.lineTo(5.3, 7.1); g.endFill(); }
		private function circ(o:Object, x:Number = 34, y:Number = 34, r:Number = 27.4, c:uint = 0xff0000):void { o.graphics.beginFill(c); o.graphics.drawCircle(x, y, r); o.graphics.endFill(); }
		private function rect(o:Object, x:Number = 0, y:Number = 0, w:Number = 70, h:Number = 70, c:uint = 0xff0000):void { o.graphics.beginFill(c); o.graphics.drawRect(x, y, w, h); o.graphics.endFill(); }
		private function bmp():BitmapData { var b:BitmapData = new BitmapData(70, 70, false, 0xf0c030); for (var i:int = 0; i < 70; i++) for (var j:int = 0; j < 70; j++) if ((int(i / 5) + int(j / 5)) % 2) b.setPixel(i, j, 0x3060c0); return b; }
		public function Test() {
			rect(this, 0, 200, 800, 200, 0x203050);
			for (var n:int = 0; n < 32; n++) {
				var i:int = n % 16, h:Sprite = new Sprite(), c:Sprite = new Sprite(), m:Shape = new Shape();
				h.x = n % 8 * 100 + 15; h.y = int(n / 8) * 100 + 15; addChild(h); h.addChild(c);
				switch (i) {
					case 0: rect(c); tri(m); break;
					case 1: case 7: rect(c); circ(m); if (i == 7) c.alpha = .5; break;
					case 2: tri(c); tri(m); break;
					case 3: rect(c); rect(m, .3, .55, 40.4, 30.7); break;
					case 4: circ(c, 40.3, 38.6); circ(m); break;
					case 5: rect(c); circ(m); var p:Shape = new Shape(); tri(p); h.addChild(p); var q:Sprite = new Sprite(); h.addChild(q); q.addChild(c); q.addChild(m); q.mask = p; break;
					case 6: rect(c); circ(m, 25, 30, 20.3); circ(m, 42, 38, 20.3); break;
					case 8: c.addChild(new Bitmap(bmp())); circ(m); break;
					case 9: var b:Bitmap = new Bitmap(bmp(), "auto", true); b.rotation = 20; b.x = 15; c.addChild(b); circ(m); break;
					case 10: rect(c); c.graphics.beginFill(0x00c000); c.graphics.moveTo(0, 0); c.graphics.lineTo(70, 47); c.graphics.lineTo(70, 70); c.graphics.lineTo(0, 70); c.graphics.endFill(); circ(m); break;
					case 11: c.graphics.lineStyle(16, 0xff0000); c.graphics.moveTo(0, 12); c.graphics.lineTo(70, 55); circ(m); break;
					case 12: rect(c); c.scrollRect = new Rectangle(.4, .6, 40.3, 30.2); break;
					case 13: rect(c); c.scrollRect = new Rectangle(4, 4, 40, 30); c.rotation = 20; c.x = 20; break;
					case 14: rect(c); m.graphics.lineStyle(10, 0); m.graphics.drawCircle(34, 34, 22); break;
					case 15: rect(c, 10, 10, 50, 50); c.filters = [new BlurFilter(6, 6)]; tri(m); break;
				}
				if (i != 12 && i != 13) { if (!m.parent) h.addChild(m); c.mask = m; }
			}
			trace("ok");
		}
	}
}
