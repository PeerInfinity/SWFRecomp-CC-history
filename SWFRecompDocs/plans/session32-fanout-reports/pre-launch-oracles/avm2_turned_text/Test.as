package {
  import flash.display.*; import flash.text.*;
  // Text on turned (3D) objects, HIGH. DejaVu Sans embedded as DefineFont3. Cell 200 x 130 px.
  // Row 1: a TextField with rotationY 50, rotationX 50, all three. Row 2: a flat field inside a turned sprite, a field with z = 150, a turned field with background, border and two sizes.
  // Row 3: static-size check (flat field), a turned sprite with a field and a shape under it, a turned field at 40 px.
  [SWF(width="600", height="390", backgroundColor="#ffffff", frameRate="24")]
  public class Test extends Sprite {
    [Embed(source="DejaVuSans.ttf", fontName="DV", embedAsCFF="false", unicodeRange="U+0041-007A,U+0020")] private static const F:Class;
    private function tf(p:DisplayObjectContainer, x:Number, y:Number, size:int, s:String):TextField {
      var t:TextField = new TextField(); t.embedFonts = true; t.selectable = false; t.autoSize = "left"; t.multiline = true;
      t.defaultTextFormat = new TextFormat("DV", size, 0x203060); t.text = s; t.x = x; t.y = y; p.addChild(t); return t;
    }
    public function Test() {
      Font.registerFont(F); var t:TextField, s:Sprite;
      t = tf(this, 20, 30, 18, "Turned field\nsecond line"); t.rotationY = 50;
      t = tf(this, 220, 30, 18, "Turned field\nsecond line"); t.rotationX = 50;
      t = tf(this, 420, 30, 18, "Turned field\nsecond line"); t.rotationX = 30; t.rotationY = 40; t.rotationZ = 20;
      s = new Sprite(); s.x = 20; s.y = 160; s.rotationY = 50; addChild(s); tf(s, 0, 0, 18, "In a sprite\nsecond line");
      t = tf(this, 220, 160, 18, "Far away\nsecond line"); t.z = 150;
      t = tf(this, 420, 160, 12, "Boxed small\nBIG"); t.background = true; t.backgroundColor = 0xffe080; t.border = true; t.setTextFormat(new TextFormat("DV", 24), 12, 15); t.rotationY = -40;
      tf(this, 20, 290, 18, "Flat field\nsecond line");
      s = new Sprite(); s.x = 220; s.y = 290; s.rotationX = -45; s.graphics.beginFill(0x80d0a0); s.graphics.drawRect(0, 0, 120, 60); addChild(s); tf(s, 5, 5, 18, "On a card");
      t = tf(this, 420, 280, 40, "Large"); t.rotationY = 60;
      for (var i:int = 0; i < numChildren; i++) trace(i, getChildAt(i).width, getChildAt(i).height, getChildAt(i).getBounds(this));
      trace("ok");
    }
  }
}
