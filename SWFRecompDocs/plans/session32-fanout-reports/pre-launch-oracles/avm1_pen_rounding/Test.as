// AVM1 twin of regression/avm2_pen_rounding: which twip does each drawing coordinate go to? Bounds only.
// 1/80 px steps: k/80 px = k/4 twip. Build: mtasc -cp <std> -main -version 8 -header 200:200:30 Test.as -swf test.swf
class Test {
  static var n = 0;
  static function b(name, v, f) {
    var m = _root.createEmptyMovieClip("m" + n, ++n);
    m.beginFill(0); f(m, v); m.endFill();
    var r = m.getBounds(m);
    trace(name + " " + v + ": " + r.xMin + " " + r.yMin + " " + r.xMax + " " + r.yMax);
    m.removeMovieClip();
  }
  static function main() {
    var vs = [0.0125, 0.025, 0.0375, 0.075, 0.125, 0.175, 9.325, 9.33, 9.34, 9.36, 9.375, -0.025, -0.0375, -0.075, -0.125, -9.33, -9.325, -9.34];
    for (var i = 0; i < vs.length; i++) {
      var q = vs[i];
      b("moveTo", q, function(g, v) { g.moveTo(v, v); g.lineTo(20, 0); g.lineTo(20, 20); });
      b("lineTo", q, function(g, v) { g.moveTo(20, 0); g.lineTo(v, v); g.lineTo(20, 20); });
      b("curveTo anchor", q, function(g, v) { g.moveTo(20, 0); g.curveTo(20, 20, v, v); });
      b("curveTo control", q, function(g, v) { g.moveTo(20, 0); g.curveTo(v - 20, 10, 20, 20); });
      b("two steps", q, function(g, v) { g.moveTo(v, v); g.lineTo(v + 20.03, v + 0.03); g.lineTo(v + 20.03, v + 20.03); });
      b("line width", q, function(g, v) { g.lineStyle(Math.abs(v), 0); g.moveTo(0, 0); g.lineTo(20, 0); g.lineTo(20, 20); });
    }
    trace("// Done");
  }
}
