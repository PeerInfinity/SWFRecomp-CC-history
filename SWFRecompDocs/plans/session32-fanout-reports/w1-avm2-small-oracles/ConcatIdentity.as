// Which `"a" + "b"` give one string object? A method read from a primitive
// string is cached per string object, so `===` on two reads tells. SWF 10+.
package {
import flash.display.Sprite;
public class ConcatIdentity extends Sprite {
    private static var si:Boolean = (("ab" + "c").AS3::toString === ("ab" + "c").AS3::toString);
    public function ConcatIdentity() {
        trace("static init", si);
        trace("one block", ("ab" + "c").AS3::toString === ("ab" + "c").AS3::toString);
        trace("nested", ("ab" + "c" + "d").AS3::toString === ("ab" + "c" + "d").AS3::toString);
        var p:String = "ab", q:String = "c";
        trace("locals", (p + q).AS3::toString === (p + q).AS3::toString);
        var f:* = ("ab" + "c").AS3::toString;
        if (stage != null) trace("branch");
        trace("across a label", f === ("ab" + "c").AS3::toString);
        trace("two calls", get() === get());
        trace("other method", f === get());
        var fs:Array = [];
        for (var i:int = 0; i < 2; i++) fs.push(("ab" + "c").AS3::toString);
        trace("loop", fs[0] === fs[1]);
        try { trace("in try", ("ab" + "c").AS3::toString === ("ab" + "c").AS3::toString); }
        catch (e:Error) { trace(e); }
        // a call between the two
        f = ("ab" + "c").AS3::toString; nop();
        trace("across a call", f === ("ab" + "c").AS3::toString);
    }
    private function nop():void {}
    private function get():* { return ("ab" + "c").AS3::toString; }
}
}
