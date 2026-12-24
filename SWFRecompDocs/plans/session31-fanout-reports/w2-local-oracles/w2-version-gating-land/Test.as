class Test {
  static function main(mc) {
    var r = _root;
    r.createTextField("tf", 1, 0, 0, 100, 20);
    var f = r["tf"];
    var names = ["filters","sharpness","thickness","antiAliasType","gridFitType","_x"];
    for (var i = 0; i < names.length; i++) {
      var n = names[i];
      trace("tf." + n + " read " + f[n] + " " + typeof(f[n]));
      f[n] = "W";
      trace("tf." + n + " after " + f[n] + " " + typeof(f[n]));
    }
    var o = new Object();
    o["__proto__"] = _global["Stage"];
    var s = _global["Stage"];
    var sn = ["fullScreenWidth","fullScreenHeight","fullScreenSourceRect","wmodeGPU"];
    for (var j = 0; j < sn.length; j++) {
      trace("Stage." + sn[j] + " before " + typeof(s[sn[j]]));
      o[sn[j]] = "W";
      trace("Stage." + sn[j] + " after " + typeof(s[sn[j]]) + " own " + o.hasOwnProperty(sn[j]) + " o " + typeof(o[sn[j]]));
    }
    o["wmodeGPU"] = 5;
    trace("second write Stage " + typeof(s["wmodeGPU"]) + " own " + o.hasOwnProperty("wmodeGPU"));
    var q = new Object();
    q["__proto__"] = s;
    q["fullScreenWidth"] = 5;
    trace("second object Stage " + typeof(s["fullScreenWidth"]) + " own " + q.hasOwnProperty("fullScreenWidth"));
    f["antiAliasType"] = "advanced"; f["gridFitType"] = "subpixel"; f["antiAliasType"] = 3; f["gridFitType"] = null;
    trace("valid then invalid " + f["antiAliasType"] + " " + f["gridFitType"]);
    r.createEmptyMovieClip("mc", 2);
    r.mc["antiAliasType"] = "normal"; r.mc["antiAliasType"] = "W"; r.mc["sharpness"] = "x"; r.mc["sharpness"] = "W";
    trace("clip " + r.mc["antiAliasType"] + " " + r.mc["sharpness"]);
    var p = new Object();
    p["__proto__"] = null;
    trace("null proto concat [" + ("" + p) + "]");
    trace(p);
    trace("end");
  }
}
