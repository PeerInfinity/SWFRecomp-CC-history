// Array.sort(Array.NUMERIC) below SWF 11 compares two integer atoms by their
// 32-bit difference. Which values are integer atoms? Compile for SWF 10; run
// on Linux (64-bit) and Windows (32-bit).
package {
import flash.display.Sprite;
public class AtomSort extends Sprite {
    public function AtomSort() {
        var v:Array = [1, 268435455, 268435456, 268435457, 536870911, 536870912, 1073741824,
            2147483647, 2147483648, 4294967296, 4294967297, 1099511627776, 9007199254740991,
            9007199254740992, 1.5, -0.0];
        for (var i:int = 0; i < v.length; i++) {
            pair("0", 0, v[i]);
            pair("-1", -1, v[i]);
            pair("neg", v[i], -v[i]);
            // the same value computed as a Number, so that it may stay a double
            var n:Number = Number(v[i]) * Math.sqrt(4) / 2;
            pair("computed", 0, n);
        }
        trace([287000000, -273000000, -270000000, 87000000, -245000000].sort(Array.NUMERIC));
        trace([3000000000, -2000000000, 1, 2000000000, -1].sort(Array.NUMERIC | Array.DESCENDING));
        var o:Array = [{k: 3000000000}, {k: 1}, {k: -2000000000}, {k: 268435456}];
        o.sortOn("k", Array.NUMERIC);
        trace(o[0].k, o[1].k, o[2].k, o[3].k);
    }
    private function pair(name:String, a:Number, b:Number):void {
        trace(name, a, b, "->", [a, b].sort(Array.NUMERIC), "|", [b, a].sort(Array.NUMERIC));
    }
}
}
