package { import flash.display.*; import flash.geom.*;
[SWF(width="500",height="320",backgroundColor="#ffffff",frameRate="12")]
public class Test extends Sprite { public function Test() {
 var b:BitmapData=new BitmapData(8,8,false,0xffffff); for(var y:int=0;y<8;y++)for(var x:int=0;x<8;x++) b.setPixel(x,y,((x+y)&1)?0x000000:(x*32)<<16|(y*32)<<8|0xff);
 var row:int=0; for each(var sc:Number in [1,2]) for each(var sm:Boolean in [false,true]) { for(var i:int=0;i<10;i++){ var s:Shape=new Shape(); s.graphics.beginBitmapFill(b,null,true,sm); s.graphics.drawRect(0,0,16,16); s.graphics.endFill(); s.scaleX=s.scaleY=sc; s.x=10+i*48+i*0.05; s.y=10+row*70; addChild(s);} row++; }
 trace("// Done"); } } }
