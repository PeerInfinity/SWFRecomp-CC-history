// A 64 x 64 PNG (tex.png, the texture of regression/avm1_attach_bitmap_high) loaded with loadMovie into clips, and the same bitmap 1:1
// through attachBitmap at fractions of a pixel. HIGH and LOW copies differ only in test.toml. "ready" is traced 10 frames in.
// Row 1 (y 10): loaded, scale 100, 75, 50, 40, 20, 150 at whole px. Row 2 (y 120): the same at + (.4, .45) px.
// Row 3 (y 230): loaded, rotated 30, scale 100, 40, 150. Row 4 (y 390): attachBitmap 1:1 plain, + (.1, .1) .. (.9, .9) in steps of .1, then the same smoothed (y 470).
// Build: mtasc -cp <std> -main -version 8 -header 700:560:24 Test.as -swf test.swf
class Test {
  static function main() {
    var S = [100, 75, 50, 40, 20, 150], n = 0, i, r, m;
    for (r = 0; r < 2; r++) for (i = 0; i < 6; i++) {
      m = _root.createEmptyMovieClip("l" + n, ++n); m._x = 10 + i * 100 + r * .4; m._y = 10 + r * 110 + r * .45; m._xscale = m._yscale = S[i];
      m.createEmptyMovieClip("h", 1).loadMovie("tex.png");
    }
    var T = [100, 40, 150];
    for (i = 0; i < 3; i++) { m = _root.createEmptyMovieClip("l" + n, ++n); m._x = 80 + i * 160; m._y = 230; m._xscale = m._yscale = T[i]; m._rotation = 30; m.createEmptyMovieClip("h", 1).loadMovie("tex.png"); }
    var C = _global["flash"]["display"]["BitmapData"], b = new C(64, 64, false, 0);
    for (var y = 0; y < 64; y++) for (var x = 0; x < 64; x++) b.setPixel(x, y, ((x * 37 + y * 11) & 255) << 16 | (((x * 5) ^ (y * 91)) & 255) << 8 | ((x * y * 7) & 255));
    for (r = 0; r < 2; r++) for (i = 1; i < 10; i++) {
      m = _root.createEmptyMovieClip("a" + n, ++n); m.attachBitmap(b, 1, "auto", r == 1); m._x = 10 + (i - 1) * 72 + i / 10; m._y = 390 + r * 80 + i / 10;
    }
    var t = 0;
    _root.onEnterFrame = function() { if (++t == 10) { trace("loaded " + _root.l0.h._width + " " + _root.l5._width + " q " + _root._quality); trace("ready"); } };
  }
}
