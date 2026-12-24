// Result of BitmapData.draw with each blend mode over a grid of alphas, read
// with getPixel32. The exact result alpha is sa + da * (255 - sa) / 255.
package {
import flash.display.*;
import flash.geom.*;
public class BlendAlpha extends Sprite {
    public function BlendAlpha() {
        var modes:Array = [BlendMode.NORMAL, BlendMode.MULTIPLY, BlendMode.SCREEN, BlendMode.LIGHTEN,
            BlendMode.DARKEN, BlendMode.DIFFERENCE, BlendMode.ADD, BlendMode.SUBTRACT, BlendMode.INVERT,
            BlendMode.OVERLAY, BlendMode.HARDLIGHT];
        var al:Array = [0x01, 0x33, 0x55, 0x7f, 0x80, 0xaa, 0xc8, 0xdd, 0xfe, 0xff];
        for each (var m:String in modes)
            for each (var da:uint in al) {
                var line:String = m + " " + da.toString(16) + ":";
                for each (var sa:uint in al) {
                    var d:BitmapData = new BitmapData(1, 1, true, da << 24 | 0xff4080);
                    var s:BitmapData = new BitmapData(1, 1, true, sa << 24 | 0xeeaa22);
                    d.draw(s, null, null, m);
                    line += " " + d.getPixel32(0, 0).toString(16);
                }
                trace(line);
            }
    }
}
}
