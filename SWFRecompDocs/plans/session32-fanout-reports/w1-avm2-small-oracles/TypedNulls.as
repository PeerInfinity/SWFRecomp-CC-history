// Where does a null stop being an object null? A toString that returns an
// object null is not a primitive (#1050); a String null is.
package {
import flash.display.Sprite;
public class TypedNulls extends Sprite {
    public function TypedNulls() {
        var o:Object = null, st:String = null, sp:Sprite = null, a:* = null, x:XML = null;
        t("literal", function():* { return null; });
        t("String local", function():* { return st; });
        t("Object local", function():* { return o; });
        t("Sprite local", function():* { return sp; });
        t("untyped local", function():* { return a; });
        t("XML local", function():* { return x; });
        t("null as String", function():* { return null as String; });
        t("null as Sprite", function():* { return null as Sprite; });
        t("String then Object", function():* { var y:Object = st; return y; });
        t("String then Sprite", function():* { var y:Sprite = (st as Object) as Sprite; return y; });
        t("Object then String", function():* { var y:String = o as String; return y; });
        t("unset Object var", function():* { var y:Object; return y; });
        t("unset String var", function():* { var y:String; return y; });
        t("native object null", function():* { return new Sprite().parent; });
        t("native string null", function():* { return new Sprite().loaderInfo; });
        t("match", function():* { return "a".match(/b/); });
        t("String result", function():String { return null; });
        t("Object result", function():Object { return null; });
        t("array element", function():* { return [null][0]; });
    }
    private function t(name:String, f:Function):void {
        try { trace(name, "String:", String({toString: f, valueOf: function():* { return "valueOf"; }})); }
        catch (e:Error) { trace(name, "String: error", e.errorID); }
        try { trace(name, "Number:", Number({valueOf: f, toString: function():* { return "7"; }})); }
        catch (e:Error) { trace(name, "Number: error", e.errorID); }
    }
}
}
