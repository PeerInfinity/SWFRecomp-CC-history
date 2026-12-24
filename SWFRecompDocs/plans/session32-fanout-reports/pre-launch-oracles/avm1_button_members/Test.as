// Members of a placed button that joined in SWF 8: what a script reads, writes, deletes and enumerates below and at that version.
// Build: make_base.py; mtasc -cp <std> -main -version 8 Test.as -swf base.swf -out svN/test.swf, then set the version byte to 6, 7, 8 or 9.
class Test {
  static function s(v) { return typeof(v) + ":" + v; }
  static function main() {
    _global.del = function(o, n) { return o[n] == undefined ? "-" : delete o[n]; };
    var b = _root.b, k = ["blendMode", "cacheAsBitmap", "filters", "scale9Grid", "tabIndex", "useHandCursor", "enabled", "trackAsMenu"], w = ["multiply", true, "F", "G", 5, false, false, true];
    var e = "", p; for (p in b) e += p + ","; trace("enum " + e);
    for (var i = 0; i < k.length; i++) {
      var n = k[i];
      trace(n + " read " + s(b[n]) + " own " + b.hasOwnProperty(n) + " proto " + s(b.__proto__[n]) + " in Button.prototype " + _global.Button.prototype.hasOwnProperty(n));
      b[n] = w[i]; trace(n + " written " + s(b[n]) + " own " + b.hasOwnProperty(n));
      b[n] = "bad"; trace(n + " bad " + s(b[n]));
      trace(n + " delete " + _global.del(b, n) + " " + s(b[n]));
    }
    e = ""; for (p in b) e += p + ","; trace("enum " + e);
    trace("// Done");
  }
}
