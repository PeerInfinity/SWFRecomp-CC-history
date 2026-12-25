import flash.display.BitmapData;
import flash.geom.Matrix;
// AVM1 twin of ../turned_ties: the same cells and the same trace. Cells 0 to 29 with a matrixType "box" object, the others with a flash.geom.Matrix.
class Test {
	static function main(root:MovieClip) {
		var C = [
			[32, 32, 90, 0, 0], [32, 32, 180, 0, 0], [32, 32, 270, 0, 0], [40, 24, 90, 0, 0], [40, 24, 180, 0, 0], [50, 50, 90, 3, 1],
			[32, 32, 45, 0, 0], [64, 64, 45, 0, 0], [48, 24, 45, 0, 0], [32, 32, 135, 0, 0], [32, 32, 225, 0, 0], [32, 32, 315, 0, 0],
			[25, 25, 36.86989764584402, 0, 0], [50, 50, 36.86989764584402, 0, 0], [40, 40, 53.13010235415598, 0, 0], [65, 65, 22.619864948040426, 0, 0], [20, 20, 30, 0, 0], [40, 40, 60, 0, 0],
			[64, 16, 0, 0, 0], [64, 16, 0, 5, 3], [100, 30, 90, -10, -4], [30, 60, 45, 7, 2], [128, 128, 45, -20, -30], [80, 80, 135, -8, -9],
			[32, 32, 90, .5, .5], [32, 32, 45, .5, 0], [32, 32, 180, .25, 0], [48, 48, 90, 0, .5], [37, 41, 90, 2, 2], [37, 41, 180, 2, 2]];
		var M = [[32, 16, -16, 32, 24, 12], [64, 64, -64, 64, 24, 12], [24, 48, -48, 24, 24, 12], [40, -30, 30, 40, 24, 12], [-32, 16, 16, 32, 24, 12], [60, 20, -20, 60, 24, 12],
			[32, 0, 16, 32, 24, 12], [32, 16, 0, 32, 24, 12], [0, 32, 32, 0, 24, 12], [50, 25, 10, 40, 24, 12], [20, 60, -60, 20, 24, 12], [16, 48, -48, 16, 24, 12]];
		for (var i = 0; i < C.length + M.length; i++) {
			var m:Object, c = i < C.length ? C[i] : M[i - C.length];
			if (i < C.length) m = {matrixType: "box", x: c[3], y: c[4], w: c[0], h: c[1], r: c[2] * Math.PI / 180};
			else m = new Matrix(c[0] / 1638.4, c[1] / 1638.4, c[2] / 1638.4, c[3] / 1638.4, c[4], c[5]);
			var s:MovieClip = root.createEmptyMovieClip("s" + i, 2 * i + 1);
			s.beginGradientFill("linear", [0, 0xff], [100, 100], [0, 255], m);
			s.moveTo(0, 0); s.lineTo(48, 0); s.lineTo(48, 24); s.lineTo(0, 24); s.lineTo(0, 0); s.endFill();
			var b:BitmapData = new BitmapData(48, 24, false, 0xffffff); b.draw(s);
			for (var y = 0; y < 24; y++) {
				var o = "";
				for (var x = 0; x < 48; x++) { var v:String = (b.getPixel(x, y) & 0xff).toString(16); o += v.length < 2 ? "0" + v : v; }
				trace(i + " " + y + ": " + o);
			}
			var h:MovieClip = root.createEmptyMovieClip("b" + i, 2 * i + 2); h.attachBitmap(b, 1);
			h._x = i % 6 * 80 + 4; h._y = Math.floor(i / 6) * 60 + 4; s._x = h._x; s._y = h._y + 28;
		}
		trace("ok");
	}
}
