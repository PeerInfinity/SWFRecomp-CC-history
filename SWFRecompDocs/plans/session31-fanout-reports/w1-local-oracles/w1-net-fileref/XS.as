class XS { static var keep = new Array();
 static function go(h) { var s = new XMLSocket(); keep.push(s); s.onConnect = function(ok) { trace(h + " onConnect " + ok); }; trace(h + " connect -> " + s.connect(h, 8000)); }
 static function main(mc) { go("localhost"); go("127.0.0.1"); go("madeuphost"); go("made.up.invalid"); trace("sync done"); } }
