// When does a weak Dictionary lose an unreachable key? One line per frame.
// Three key kinds; 0, 300 or 3000 small objects are allocated per frame.
package {
import flash.display.*;
import flash.events.*;
import flash.utils.Dictionary;
public class WeakKeys extends MovieClip {
    private var d:Array = [], n:int = 0, kept:Object = {};
    public function WeakKeys() {
        for (var i:int = 0; i < 4; i++) d.push(new Dictionary(i != 3));   // the last one is strong
        d[0][new Object()] = 1;
        d[1][new Sprite()] = 1;
        d[2][kept] = 1;
        d[3][new Object()] = 1;
        addEventListener(Event.ENTER_FRAME, tick);
    }
    private function count(x:Dictionary):int { var c:int = 0; for (var k:* in x) c++; return c; }
    private function tick(e:Event):void {
        n++;
        var before:String = d.map(function(x:*, i:int, a:Array):int { return count(x); }).join();
        for (var i:int = 0; i < (n < 20 ? 0 : n < 60 ? 300 : 3000); i++) new Object();
        var after:String = d.map(function(x:*, i:int, a:Array):int { return count(x); }).join();
        trace(n, before, after);        // before != after: it happened inside a method
        if (n == 120) removeEventListener(Event.ENTER_FRAME, tick);
    }
}
}
