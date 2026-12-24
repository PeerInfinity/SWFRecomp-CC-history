package {
  import flash.display.*; import flash.events.*;
  [SWF(width="640",height="400",frameRate="60")]
  public class Mip5 extends Sprite {
    private var v:Array = [];
    public function Mip5() {
      var b:BitmapData = new BitmapData(512, 512, false, 0);
      for (var y:int = 0; y < 512; y++) for (var x:int = 0; x < 512; x++) b.setPixel(x, y, (x * 37 + y * 11) * 257 & 0xffffff);
      for (var i:int = 0; i < 16; i++) { var o:Bitmap = new Bitmap(b, "auto", false); o.scaleX = o.scaleY = 0.5; o.x = i * 20; o.y = i * 6; addChild(o); v.push(o); }
      addEventListener(Event.ENTER_FRAME, f);
    }
    private function f(e:Event):void { for each (var o:Bitmap in v) { o.x += 1; if (o.x > 400) o.x = 0; } }
  }
}
