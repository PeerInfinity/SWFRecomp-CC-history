package {
  import flash.display.*; import flash.text.*; import flash.text.engine.*;
  // Embedded text in AVM2 fields at LOW: DefineFont3, sizes 12, 24, 48; flat, scaled (1.5, .75) and rotated 20 degrees.
  // Rows: 12, 24, 48 px. Columns: flat at a whole px, flat at (.4, .6), scaled, rotated.
  [SWF(width="1000", height="260", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    [Embed(source="DejaVuSans.ttf", fontName="DV", embedAsCFF="false", unicodeRange="U+0041-007A,U+0020")] private static const F:Class;
    public function Test() {
      Font.registerFont(F); var S:Array = [12, 24, 48], Y:Array = [10, 60, 150];
      for (var r:int = 0; r < 3; r++) for (var c:int = 0; c < 4; c++) {
        var t:TextField = new TextField(); t.embedFonts = true; t.selectable = false; t.autoSize = "left";
        t.defaultTextFormat = new TextFormat("DV", S[r], 0); t.text = r == 2 ? "Flash" : "Flash Rag dog"; t.x = 10 + c * 250; t.y = Y[r];
        if (c == 1) { t.x += .4; t.y += .6; } if (c == 2) { t.scaleX = r == 1 ? 1.2 : 1.5; t.scaleY = .75; } if (c == 3) t.rotation = 20;
        addChild(t);
      }
      trace("ok");
    }
  }
}
