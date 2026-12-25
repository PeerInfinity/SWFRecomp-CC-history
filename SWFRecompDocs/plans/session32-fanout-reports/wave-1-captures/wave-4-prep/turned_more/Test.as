package {
	import flash.display.*;
	import flash.filters.*;
	import flash.geom.*;
	// Requests 1, 2, 4, 5, 6, 7 of w2-3d-layers-report.md. 6 x 5 cells of 140 px; a card is a 64 px checker of 16 px squares.
	//  0- 2 a flat circle masks a card with rotationX 50, at three places on the stage     3 the same with a BlurFilter   4 the mask is the card's child
	//  5 a turned square masks a turned card
	//  6 perspectiveProjection on the turned card itself   7, 8 on a parent, and on its parent too   9 card in a turned parent with its own projection
	// 10 the card's children blend multiply   11 a multiply child inside a turned container that holds a turned child   12 screen on a turned container holding a turned card
	// 13 BlurFilter on a flat container holding a turned card  14 GlowFilter on it  15 a flat circle masks a flat container holding a turned card
	// 16 a flat circle masks a TURNED container holding a turned card  17 BlurFilter on a turned container holding a turned card
	// 18 turned card with scrollRect (getBounds, width)  19 the same, scrollRect set before the turn   20 container of a turned, scrolled card
	// 21 draw(container, matrix scale .75 + move) into 64 x 64   22 draw into 100 x 50   23 draw into 50 x 100  24 draw with a turned mask  25 draw with a filter on the child
	// 26 draw(container, rotated matrix)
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
		private function put(o:DisplayObject, i:int):DisplayObject { o.x = i % 6 * 140 + 38; o.y = int(i / 6) * 140 + 38; addChild(o); return o; }
		private function hold(o:DisplayObject):Sprite { var s:Sprite = new Sprite(); s.addChild(o); return s; }
		private function turned(rx:Number = 0, ry:Number = 45):Sprite { var c:Sprite = card(); c.rotationX = rx; c.rotationY = ry; return c; }
		private function said(i:int, o:DisplayObject):void {
			var p:Point = o.localToGlobal(new Point(64, 64)), q:Point = o.localToGlobal(new Point(0, 64));
			trace(i, o.width, o.height, o.getBounds(this), p, q, o.globalToLocal(new Point(o.x + 20, o.y + 20)));
		}
		public function Test() {
			var i:int, c:Sprite, h:Sprite, m:DisplayObject, pp:PerspectiveProjection;
			for (i = 0; i < 4; i++) {
				c = card(); put(c, i); c.rotationX = 50; m = put(circle(), i); c.mask = m;
				if (i == 3) c.filters = [new BlurFilter(8, 8)];
			}
			c = card(); m = circle(); c.addChild(m); c.mask = m; c.rotationX = 50; put(c, 4);
			c = turned(); put(c, 5); m = new Shape(); rect(m, 0, 8, 8, 48, 48); m.rotationX = 50; put(m, 5); c.mask = m;
			c = turned(); pp = new PerspectiveProjection(); pp.fieldOfView = 120; c.transform.perspectiveProjection = pp; put(c, 6); said(6, c);
			for (i = 7; i < 9; i++) {
				c = turned(); h = hold(c); pp = new PerspectiveProjection(); pp.fieldOfView = 120; pp.projectionCenter = new Point(0, 0); h.transform.perspectiveProjection = pp;
				if (i == 8) { h = hold(h); pp = new PerspectiveProjection(); pp.fieldOfView = 20; h.transform.perspectiveProjection = pp; }
				put(h, i); said(i, c);
			}
			c = turned(50, 0); h = hold(c); h.rotationY = 45; pp = new PerspectiveProjection(); pp.fieldOfView = 120; h.transform.perspectiveProjection = pp; put(h, 9); said(9, c);
			c = turned(); m = new Shape(); rect(m, 0xff8080, 20, 20, 30, 30); m.blendMode = "multiply"; c.addChild(m); put(c, 10);
			h = card(); m = turned(50, 0); m.blendMode = "multiply"; h.addChild(m); h.rotationY = 45; put(h, 11);
			m = new Shape(); rect(m, 0x804020, 0, 0, 64, 64); put(m, 12); h = hold(turned(50, 0)); h.rotationY = 45; h.blendMode = "screen"; put(h, 12);
			for (i = 13; i < 18; i++) {
				h = hold(turned(i > 15 ? 50 : 0, i > 15 ? 0 : 45)); put(h, i); if (i > 15) h.rotationY = 45;
				if (i == 13 || i == 17) h.filters = [new BlurFilter(8, 8)];
				if (i == 14) h.filters = [new GlowFilter(0xff0000, 1, 8, 8, 2)];
				if (i == 15 || i == 16) h.mask = put(circle(), i);
			}
			c = turned(); put(c, 18); said(18, c); c.scrollRect = new Rectangle(8, 8, 40, 40); said(18, c);
			c = card(); c.scrollRect = new Rectangle(8, 8, 40, 40); c.rotationY = 45; put(c, 19); said(19, c);
			c = turned(); c.scrollRect = new Rectangle(8, 8, 40, 40); h = hold(c); put(h, 20); said(20, h);
			for (i = 21; i < 27; i++) {
				c = turned(); h = hold(c);
				if (i == 24) { m = new Shape(); rect(m, 0, 8, 8, 48, 48); m.rotationX = 50; h.addChild(m); c.mask = m; }
				if (i == 25) c.filters = [new GlowFilter(0xff0000, 1, 8, 8, 2)];
				var mx:Matrix = i == 21 ? new Matrix(.75, 0, 0, .75, 8, 4) : i == 26 ? new Matrix(.8, .4, -.4, .8, 24, 0) : null;
				var b:BitmapData = new BitmapData(i == 22 ? 100 : i == 23 ? 50 : 64, i == 22 ? 50 : i == 23 ? 100 : 64, false, 0xd0d0d0);
				b.draw(h, mx); put(new Bitmap(b), i);
			}
			addEventListener("enterFrame", again);
		}
		private function again(e:Object):void {
			removeEventListener("enterFrame", again);
			for (var i:int = 0; i < numChildren; i++) { var o:DisplayObject = getChildAt(i); trace("c", i, o.x, o.y, o.width, o.height, o.getBounds(this)); }
			trace("ok");
		}
	}
}
