// AVM1 twin of ../high_masks with setMask: 6 x 2 cells of 100 px; the second row stands on dark blue. 0 triangle mask, rect; 1 circle-like curve mask, rect; 2 the same triangle as mask and content; 3 rect mask at (.3, .55);
// 4 curve mask, content _alpha 50; 5 curve mask, two fills that meet on a diagonal
class Test {
	static function tri(m:MovieClip, c) { m.beginFill(c); m.moveTo(5.3, 7.1); m.lineTo(61.7, 22.4); m.lineTo(18.2, 63.9); m.lineTo(5.3, 7.1); m.endFill(); }
	static function blob(m:MovieClip, c) { m.beginFill(c); m.moveTo(34, 6.6); m.curveTo(61.4, 6.6, 61.4, 34); m.curveTo(61.4, 61.4, 34, 61.4); m.curveTo(6.6, 61.4, 6.6, 34); m.curveTo(6.6, 6.6, 34, 6.6); m.endFill(); }
	static function rect(m:MovieClip, x, y, w, h, c) { m.beginFill(c); m.moveTo(x, y); m.lineTo(x + w, y); m.lineTo(x + w, y + h); m.lineTo(x, y + h); m.lineTo(x, y); m.endFill(); }
	static function main(root:MovieClip) {
		rect(root, 0, 100, 600, 100, 0x203050);
		for (var n = 0; n < 12; n++) {
			var i = n % 6, h:MovieClip = root.createEmptyMovieClip("h" + n, n + 1), c:MovieClip = h.createEmptyMovieClip("c", 1), m:MovieClip = h.createEmptyMovieClip("m", 2);
			h._x = i * 100 + 15; h._y = Math.floor(n / 6) * 100 + 15;
			if (i == 2) tri(c, 0xff0000); else rect(c, 0, 0, 70, 70, 0xff0000);
			if (i == 0 || i == 2) tri(m, 0); else if (i == 3) rect(m, .3, .55, 40.4, 30.7, 0); else blob(m, 0);
			if (i == 4) c._alpha = 50;
			if (i == 5) { c.beginFill(0x00c000); c.moveTo(0, 0); c.lineTo(70, 47); c.lineTo(70, 70); c.lineTo(0, 70); c.lineTo(0, 0); c.endFill(); }
			c.setMask(m);
		}
		trace("ok");
	}
}
