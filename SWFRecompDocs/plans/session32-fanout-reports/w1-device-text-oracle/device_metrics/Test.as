package {
  import flash.display.*; import flash.text.*;
  // Device-font metrics of two known files, for w1-device-text. Trace only. NOT COMPILED by its author (no AS3 compiler in the cloud box).
  // Build: mxmlc -target-player=11.1 -omit-trace-statements=false -static-link-runtime-shared-libraries Test.as -o test.swf
  [SWF(width="400", height="400")]
  public class Test extends Sprite {
    private function probe(tag:String, font:String, size:Object, sx:Number, sy:Number, rot:Number, align:String, s:String, px:Number = 100, py:Number = 50):void {
      var t:TextField = new TextField(); t.width = 101; t.height = 60; t.multiline = true;
      t.defaultTextFormat = new TextFormat(font, size, 0, null, null, null, null, null, align);
      t.text = s; t.x = px; t.y = py; t.scaleX = sx; t.scaleY = sy; t.rotation = rot; addChild(t);
      var m:TextLineMetrics = t.getLineMetrics(0);
      trace(tag, font, size, sx, sy, rot, align, "|", m.x, m.width, m.height, m.ascent, m.descent, m.leading, "|", t.textWidth, t.textHeight, "|",
            t.getCharBoundaries(0), t.getCharBoundaries(1), t.getCharIndexAtPoint(5, 5));
      removeChild(t);
    }
    public function Test() {
      stage.scaleMode = "noScale";
      var f:String, i:int, r:Number;
      for each (f in ["Noto Sans", "Tinos"]) {
        for (i = 1; i <= 30; i++) probe("size", f, i, 1, 1, 0, "left", "Hello\nworld");
        for each (r in [0.1, 0.2, 0.25, 0.3, 0.75, 1.1, 1.25, 1.5, 1.7, 3]) {
          probe("scale", f, 10, r, r, 0, "left", "Hello\nworld");
          probe("scaleX", f, 10, r, 1, 0, "left", "Hello\nworld");
          probe("scaleY", f, 10, 1, r, 0, "left", "Hello\nworld");
        }
        for each (r in [-1, -2]) { probe("flip", f, 10, 1, r, 0, "left", "Hello"); probe("flip", f, 10, r, 1, 0, "left", "Hello"); probe("flip", f, 10, r, r, 0, "left", "Hello"); }
        for each (r in [1, 10, 30, 45, 60, 89, 90, 135, 180, 270]) probe("turn", f, 20, 1, 1, r, "left", "Hello");
        for each (var a:String in ["center", "right"]) for each (r in [1, 1.5, 2]) for each (var w:String in ["H", "He", "Hel"]) probe("align", f, 12, r, r, 0, a, w);
        probe("at", f, 12, 2, 2, 0, "left", "Hello", 33.35, 20.6);
      }
      trace("done");
    }
  }
}
