// Oracle probe for w2-avm2-text. Not built or run yet (no mxmlc in the cloud).
// Build twice: -swf-version=10 and -swf-version=38, each with
// ruffle-tests/tests/swfs/avm2/edittext_bottom_scroll_v_basic/TestFont.ttf beside it.
package {
import flash.display.*;
import flash.filters.BlurFilter;
import flash.geom.*;
import flash.text.*;
import flash.text.engine.*;

public class Test extends Sprite {
    [Embed(source="TestFont.ttf", fontName="TestFont", embedAsCFF="false", unicodeRange="U+0061-U+0064")]
    private var TestFont:Class;

    public function Test() {
        // 1. Is a selection replaced? Version x stage x range.
        for each (var on:Boolean in [false, true])
            for each (var r:Array in [[0, 1], [0, 2], [1, 2], [1, 3], [2, 4], [0, 4]])
                sel(on, r[0], r[1]);
        // 2. Which properties does defaultTextFormat take from the text?
        paragraph();
        // 3. Advances of an embedded font under each anti-alias / grid-fit mode.
        for each (var aa:String in ["normal", "advanced"])
            for each (var gf:String in ["none", "pixel", "subpixel"])
                for each (var size:int in [13, 37, 100])
                    advances(aa, gf, size);
        // 4. What recreateTextLine resets.
        recreate();
        // 5. bottomScrollV in a field lower than one line.
        scroll();
        trace("// Done");
    }

    private function sel(on:Boolean, a:int, b:int):void {
        var t:TextField = new TextField();
        if (on) addChild(t);
        t.text = "abcd";
        t.setTextFormat(new TextFormat(null, 20), 0, 1);
        t.setTextFormat(new TextFormat(null, 30), 1, 2);
        t.setTextFormat(new TextFormat(null, 40), 2, 4);
        t.setSelection(a, b);
        t.replaceSelectedText("X");
        var s:String = "";
        for (var i:int = 0; i < t.length; i++) s += t.getTextFormat(i, i + 1).size + ",";
        trace("sel", on, a, b, t.text, s, t.defaultTextFormat.size, t.selectionBeginIndex, t.selectionEndIndex);
        if (on) removeChild(t);
    }

    private function paragraph():void {
        var t:TextField = new TextField();
        t.text = "ab";
        var f:TextFormat = new TextFormat("Arial", 20, 0xff0000, true, true, true, "u", "w", "right", 3, 4, 5, 6);
        f.blockIndent = 7; f.bullet = true; f.kerning = true; f.letterSpacing = 2; f.tabStops = [10, 20];
        t.setTextFormat(f);
        t.appendText("");
        var d:TextFormat = t.defaultTextFormat;
        trace("paragraph", d.font, d.size, d.color, d.bold, d.italic, d.underline, d.url, d.target, d.align,
            d.leftMargin, d.rightMargin, d.indent, d.leading, d.blockIndent, d.bullet, d.kerning, d.letterSpacing, d.tabStops);
    }

    private function advances(aa:String, gf:String, size:int):void {
        var t:TextField = new TextField();
        t.embedFonts = true;
        t.antiAliasType = aa;
        t.gridFitType = gf;
        t.defaultTextFormat = new TextFormat("TestFont", size);
        t.x = 2; t.width = 546;
        t.text = "abcd";
        t.autoSize = "center";
        var s:String = "";
        for (var i:int = 0; i < 4; i++) s += t.getCharBoundaries(i).x + ",";
        trace("advances", aa, gf, size, "x", t.x, "w", t.width, "textWidth", t.textWidth, s);
    }

    private function recreate():void {
        var b:TextBlock = new TextBlock(new TextElement("abc abc", new ElementFormat()));
        var l:TextLine = b.createTextLine(null, 500);
        addChild(l);
        l.filters = [new BlurFilter()];
        l.scrollRect = new Rectangle(1, 2, 3, 4);
        l.transform.colorTransform = new ColorTransform(.5, .5, .5, .5, 1, 2, 3, 4);
        l.cacheAsBitmap = true;
        l.mouseEnabled = false; l.mouseChildren = false; l.doubleClickEnabled = true;
        l.userData = "u";
        b.recreateTextLine(l, null, 500);
        trace("recreate", l.filters.length, l.scrollRect, l.transform.colorTransform, l.cacheAsBitmap,
            l.mouseEnabled, l.mouseChildren, l.doubleClickEnabled, l.userData);
    }

    private function scroll():void {
        for each (var h:int in [1, 10, 20, 30]) {
            var t:TextField = new TextField();
            t.multiline = true; t.embedFonts = true;
            t.defaultTextFormat = new TextFormat("TestFont", 40);
            t.height = h;
            t.text = "a\nb\nc";
            for (var v:int = 1; v <= 3; v++) { t.scrollV = v; trace("scroll", h, t.scrollV, t.maxScrollV, t.bottomScrollV); }
        }
    }
}
}
