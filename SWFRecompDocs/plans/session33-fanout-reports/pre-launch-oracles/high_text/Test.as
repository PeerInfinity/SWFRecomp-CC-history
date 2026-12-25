package {
	import flash.display.*;
	import flash.text.*;
	// Embedded text (DefineFont3, Liberation Sans "ls" and Serif "lt", antiAliasType normal unless named), black on white, 1000 x 900.
	// Block A (y 10 to 420): one line per size 8, 10, 12, 14, 18, 24, 36, 48; left half Sans, right half Serif; pens on whole pixels.
	// Block B (y 430 to 610): 14 and 24 px Sans; x and y of the field moved by 0, .25, .3, .5, .7, .95 px (columns); the letters stand apart so that each can be read alone.
	// Block C (y 620 to 760): 24 px Sans: rotated 20 degrees; scaled .7; scaled 1.3 x 1; alpha .5; antiAliasType advanced; red on dark blue ground
	// Block D (y 770 to 890): a line of 40 px "O", "I", "/", "-" and "o" for flat tops, stems and diagonals, Sans then Serif
	public class Test extends Sprite {
		[Embed(source="LiberationSans-Regular.ttf", fontName="ls", unicodeRange="U+0020-007E", embedAsCFF="false", mimeType="application/x-font")] private var A:Class;
		[Embed(source="LiberationSerif-Regular.ttf", fontName="lt", unicodeRange="U+0020-007E", embedAsCFF="false", mimeType="application/x-font")] private var B:Class;
		private function put(s:String, font:String, size:int, x:Number, y:Number, c:uint = 0, aa:String = "normal"):TextField {
			var t:TextField = new TextField(); t.embedFonts = true; t.selectable = false; t.antiAliasType = aa; t.autoSize = "left";
			t.defaultTextFormat = new TextFormat(font, size, c); t.text = s; t.x = x; t.y = y; addChild(t); return t;
		}
		public function Test() {
			var y:Number = 10, i:int, t:TextField;
			for each (var z:int in [8, 10, 12, 14, 18, 24, 36, 48]) { put("Hamburgefonstiv 0123", "ls", z, 10, y); put("Hamburgefonstiv 0123", "lt", z, 510, y); y += int(z * 1.3) + 14; }
			var d:Array = [0, .25, .3, .5, .7, .95];
			for (i = 0; i < 6; i++) { put("O x l e s", "ls", 14, 10 + i * 160 + d[i], 430, 0); put("O x l e s", "ls", 14, 10 + i * 160, 460 + d[i], 0); put("O x l e s", "ls", 24, 10 + i * 160 + d[i], 500, 0); put("O x l e s", "ls", 24, 10 + i * 160, 550 + d[i], 0); }
			t = put("Turned gO x", "ls", 24, 20, 630); t.rotation = 20;
			t = put("Small gO x", "ls", 24, 180, 640); t.scaleX = t.scaleY = .7;
			t = put("Wide gO x", "ls", 24, 320, 640); t.scaleX = 1.3;
			t = put("Half gO x", "ls", 24, 520, 640); t.alpha = .5;
			t = put("Advanced gO x", "ls", 24, 660, 640, 0, "advanced");
			graphics.beginFill(0x203050); graphics.drawRect(840, 630, 150, 50); graphics.endFill(); put("Red gO x", "ls", 24, 850, 640, 0xff0000);
			put("O I / - o", "ls", 40, 10, 780); put("O I / - o", "lt", 40, 510, 780);
			trace("ok");
		}
	}
}
