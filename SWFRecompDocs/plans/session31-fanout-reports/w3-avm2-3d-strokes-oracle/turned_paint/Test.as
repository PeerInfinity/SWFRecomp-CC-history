package {
    import flash.display.*;

    // What a turned display object looks like: perspective, order of the turns, a
    // turned child in a turned parent, a stroke and a bitmap.
    [SWF(width="400", height="400", backgroundColor="#ffffff")]
    public class Test extends Sprite {
        private function card(x:Number, y:Number, line:Boolean = false):Shape {
            var s:Shape = new Shape();
            if (line) s.graphics.lineStyle(4, 0);
            for (var i:int = 0; i < 16; i++) {
                s.graphics.beginFill((i + int(i / 4)) % 2 ? 0x3060c0 : 0xf0c030);
                s.graphics.drawRect((i % 4) * 25 - 50, int(i / 4) * 25 - 50, 25, 25);
                s.graphics.endFill();
            }
            s.x = x; s.y = y;
            return s;
        }
        public function Test() {
            var s:Shape = card(70, 70); s.rotationX = 50; addChild(s);
            s = card(200, 70); s.rotationY = 50; addChild(s);
            s = card(330, 70, true); s.rotationX = 30; s.rotationY = 40; s.rotationZ = 20; addChild(s);
            s = card(70, 200); s.z = 200; addChild(s);
            var p:Sprite = new Sprite(); p.x = 200; p.y = 200; p.rotationY = -40; addChild(p);
            s = card(0, 0); s.rotationX = 40; s.scaleX = 0.8; p.addChild(s);
            var b:Bitmap = new Bitmap(new BitmapData(8, 8, false, 0xff0000));
            for (var i:int = 0; i < 64; i++) if ((i + int(i / 8)) % 2) b.bitmapData.setPixel(i % 8, int(i / 8), 0x00a000);
            b.scaleX = b.scaleY = 12; b.x = 280; b.y = 150; b.rotationY = 45; addChild(b);
            s = card(70, 330); s.rotationY = 120; addChild(s);
            var m:Sprite = new Sprite(); m.x = 200; m.y = 330; m.scaleX = 0.7; addChild(m);
            s = card(0, 0); s.rotationX = -60; m.addChild(s);
            s = card(330, 330); s.rotationX = 85; addChild(s);
        }
    }
}
