// AVM1 hitTest(x, y, true) at fractions of a pixel, on strokes and on a timeline shape. Fills of the drawing API are
// known (regression/avm1_hittest_drawing_edge_rule: the point goes to a whole pixel, a half to the even one).
// Each line steps 1/20 px at a time from 1.5 px outside to 1.5 px inside an edge; "#" = hit.
// Build: make_base.py, then mtasc -cp <std> -main -version 8 Test.as -swf base.swf -out test.swf
class Test {
  static var n = 10;
  static function clip(w, kind, x, y) {
    var m = _root.createEmptyMovieClip("m" + n, ++n);
    m.lineStyle(w, 0, 100, false, "normal", "none", "miter");
    if (kind == "line") { m.moveTo(-20, 0); m.lineTo(20, 0); }
    if (kind == "slant") { m.moveTo(-20, -10); m.lineTo(20, 10); }
    if (kind == "curve") { m.moveTo(-20, 0); m.curveTo(0, 30, 20, 0); }
    if (kind == "square") { m.moveTo(-20, -20); m.lineTo(20, -20); m.lineTo(20, 20); m.lineTo(-20, 20); m.lineTo(-20, -20); }
    if (kind == "filled") { m.beginFill(255); m.moveTo(-20, -20); m.lineTo(20, -20); m.lineTo(20, 20); m.lineTo(-20, 20); m.lineTo(-20, -20); m.endFill(); }
    m._x = x; m._y = y;
    return m;
  }
  static function scan(label, m, x, y, dx, dy) {
    var h = "";
    for (var i = -30; i <= 30; i++) h += m.hitTest(x + dx * i / 20, y + dy * i / 20, true) ? "#" : ".";
    trace(label + " (" + x + "," + y + ") (" + dx + "," + dy + ") " + h);
  }
  static function main() {
    var pos = [[200, 200], [200.25, 200.35], [200.5, 200.6]], w = [0, 1, 2, 3, 5, 10, 60], k = ["line", "slant", "curve", "square", "filled"];
    for (var p = 0; p < pos.length; p++) for (var i = 0; i < w.length; i++) for (var j = 0; j < k.length; j++) {
      var m = clip(w[i], k[j], pos[p][0], pos[p][1]), l = k[j] + " w" + w[i] + " at " + pos[p][0] + "," + pos[p][1], hw = w[i] / 2;
      if (j < 2) { scan(l + " top", m, 200, 200 - hw, 0, 1); scan(l + " bottom", m, 200, 200 + hw, 0, 1); }
      if (j == 2) { scan(l + " top", m, 200, 215 - hw, 0, 1); scan(l + " bottom", m, 200, 215 + hw, 0, 1); }
      if (j != 1 && j != 2) { scan(l + " outer left", m, 180 - (j == 0 ? 0 : hw), 200, 1, 0); scan(l + " outer right", m, 220 + (j == 0 ? 0 : hw), 200, 1, 0); }
      if (j == 3) { scan(l + " inner left", m, 180 + hw, 200, 1, 0); scan(l + " inner bottom", m, 200, 220 - hw, 0, 1); }
      m.removeMovieClip();
    }
    var s = _root.s;
    scan("timeline left", s, 100, 320, 1, 0); scan("timeline right", s, 140, 320, 1, 0);
    scan("timeline top", s, 120, 300, 0, 1); scan("timeline bottom", s, 120, 340, 0, 1);
    trace("// Done");
  }
}
