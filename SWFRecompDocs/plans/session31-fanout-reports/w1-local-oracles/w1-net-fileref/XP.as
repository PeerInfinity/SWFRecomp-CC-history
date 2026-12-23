class XP { static var keep = new Array();
 static function go(h, p) { var s = new XMLSocket(); keep.push(s); s.onConnect = function(ok) { trace(h + ":" + p + " onConnect " + ok); }; trace(h + ":" + p + " (" + typeof(p) + ") connect -> " + s["connect"](h, p)); }
 static function main(mc) { go("localhost", 80); go("localhost", 0); go("localhost", 1023); go("localhost", 1024); go("localhost", 2229); go("localhost", 65535); go("localhost", 65536); go("localhost", -1); go("localhost", undefined); go("localhost", "8000"); go("madeuphost", 2229); go("madeuphost", 80); go("", 8000); go(null, 8000); go("http://localhost", 8000);
  var s = new XMLSocket(); keep.push(s); trace("first " + s.connect("madeuphost", 2229)); trace("second " + s.connect("madeuphost", 2229)); trace("sync done"); } }
