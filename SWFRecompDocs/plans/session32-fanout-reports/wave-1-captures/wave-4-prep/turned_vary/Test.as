package {
	import flash.display.*;
	import flash.filters.*;
	import flash.geom.*;
	// Variants of ../turned_more, 6 x 7 cells of 140 px, the same card. Traces: size, bounds, localToGlobal of (64, 64), globalToLocal.
	//  0- 5 a card with rotationY 45 and its OWN projection: fieldOfView 30, 55, 90, 120; 90 with projectionCenter (0, 0); 90 with (700, 0)
	//  6- 9 card rotationX 50 in a parent with rotationY 45 whose projection has fieldOfView 30, 55, 90; 90 on the grandparent instead     10 rotationZ 30, own 90   11 rotationX 50, own 90
	// 12-17 draw(container of a turned card, matrix): move (8, 4); scale .75; scale 1.5; rotate 30 degrees; scale (1, .5); null, all into 64 x 64
	// 18-23 masks: flat card, mask rotationX 50; turned card, mask rotationZ 30 (2D); turned card, mask z = 10; turned card, mask z = 0 set; flat container of a turned mask; turned container (rotationY 45) of a turned card, flat circle inside it as its mask
	// 24-29 flat circle at (32, 32) masking a turned container of a FLAT card; the same with cacheAsBitmap; a container of a container; circle masks flat container of turned container; mask in another turned container; none
	// 30-35 BlurFilter on a masked turned card: 4 x 4, 8 x 8, 16 x 16, GlowFilter, DropShadowFilter, blur on the mask instead
	// 36-41 scrollRect (8, 8, 40, 40) then turned: rotationY 0, 30, 45; rotationX 50; scrollRect (0, 0, 30, 60), 45; the same at the stage's centre
	public class Test extends Sprite {
		private function rect(s:Object, c:uint, x:Number, y:Number, w:Number, h:Number):void {
			s.graphics.beginFill(c); s.graphics.drawRect(x, y, w, h); s.graphics.endFill();
		}
		private function card():Sprite {
			var s:Sprite = new Sprite();
			for (var i:int = 0; i < 16; i++) rect(s, (i + int(i / 4)) % 2 ? 0x3060c0 : 0xf0c030, i % 4 * 16, int(i / 4) * 16, 16, 16);
			return s;
		}
		private function circle():Shape {
			var m:Shape = new Shape(); m.graphics.beginFill(0); m.graphics.drawCircle(32, 32, 22); m.graphics.endFill(); return m;
		}
		private function square():Shape { var m:Shape = new Shape(); rect(m, 0, 8, 8, 48, 48); return m; }
		private function put(o:DisplayObject, i:int):DisplayObject { o.x = i % 6 * 140 + 38; o.y = int(i / 6) * 140 + 38; addChild(o); return o; }
		private function hold(o:DisplayObject):Sprite { var s:Sprite = new Sprite(); s.addChild(o); return s; }
		private function turned(rx:Number = 0, ry:Number = 45):Sprite { var c:Sprite = card(); if (rx) c.rotationX = rx; if (ry) c.rotationY = ry; return c; }
		private function proj(f:Number, x:Number = NaN, y:Number = 0):PerspectiveProjection {
			var p:PerspectiveProjection = new PerspectiveProjection(); p.fieldOfView = f; if (x == x) p.projectionCenter = new Point(x, y); return p;
		}
		private function said(i:int, o:DisplayObject):void {
			trace(i, o.width, o.height, o.getBounds(this), o.localToGlobal(new Point(64, 64)), o.globalToLocal(new Point(i % 6 * 140 + 58, int(i / 6) * 140 + 58)));
		}
		public function Test() {
			var i:int, c:Sprite, h:Sprite, m:DisplayObject;
			var fov:Array = [30, 55, 90, 120, 90, 90];
			for (i = 0; i < 6; i++) { c = turned(); c.transform.perspectiveProjection = i < 4 ? proj(fov[i]) : proj(90, i == 4 ? 0 : 700, 0); put(c, i); said(i, c); }
			for (i = 6; i < 10; i++) {
				c = turned(50, 0); h = hold(c); h.rotationY = 45;
				if (i < 9) h.transform.perspectiveProjection = proj(fov[i - 6]); else { h = hold(h); h.transform.perspectiveProjection = proj(90); }
				put(h, i); said(i, c);
			}
			c = card(); c.rotationZ = 30; c.transform.perspectiveProjection = proj(90); put(c, 10); said(10, c);
			c = turned(50, 0); c.transform.perspectiveProjection = proj(90); put(c, 11); said(11, c);
			var r:Number = Math.PI / 6;
			var mx:Array = [new Matrix(1, 0, 0, 1, 8, 4), new Matrix(.75, 0, 0, .75), new Matrix(1.5, 0, 0, 1.5), new Matrix(Math.cos(r), Math.sin(r), -Math.sin(r), Math.cos(r), 20, 0), new Matrix(1, 0, 0, .5), null];
			for (i = 0; i < 6; i++) { var b:BitmapData = new BitmapData(64, 64, false, 0xd0d0d0); b.draw(hold(turned()), mx[i]); put(new Bitmap(b), 12 + i); }
			c = card(); put(c, 18); m = square(); m.rotationX = 50; c.mask = put(m, 18);
			c = turned(); put(c, 19); m = square(); m.rotation = 30; c.mask = put(m, 19);
			c = turned(); put(c, 20); m = square(); m.z = 10; c.mask = put(m, 20);
			c = turned(); put(c, 21); m = square(); m.z = 0; c.mask = put(m, 21);
			c = card(); put(c, 22); m = square(); m.rotationX = 50; h = hold(m); c.mask = put(h, 22);
			c = turned(50, 0); h = hold(c); h.rotationY = 45; m = circle(); h.addChild(m); c.mask = m; put(h, 23);
			for (i = 24; i < 28; i++) {
				h = hold(i == 27 ? turned() : card()); if (i != 27) h.rotationY = 45; if (i == 25) h.cacheAsBitmap = true; if (i > 25) h = hold(h);
				put(h, i); h.mask = put(circle(), i);
			}
			c = turned(); put(c, 28); m = circle(); h = hold(m); h.rotationY = 45; put(h, 28); c.mask = m;
			var fl:Array = [new BlurFilter(4, 4), new BlurFilter(8, 8), new BlurFilter(16, 16), new GlowFilter(0xff0000, 1, 8, 8, 2), new DropShadowFilter(6, 45, 0, 1, 4, 4), new BlurFilter(8, 8)];
			for (i = 30; i < 36; i++) { c = turned(50, 0); put(c, i); m = put(circle(), i); c.mask = m; if (i < 35) c.filters = [fl[i - 30]]; else m.filters = [fl[5]]; }
			for (i = 36; i < 42; i++) {
				c = card(); c.scrollRect = i < 40 ? new Rectangle(8, 8, 40, 40) : new Rectangle(0, 0, 30, 60);
				if (i == 39) c.rotationX = 50; else c.rotationY = [0, 30, 45, 0, 45, 45][i - 36];
				put(c, i); if (i == 41) { c.x = 420; c.y = 490; } said(i, c);
			}
			trace("ok");
		}
	}
}
